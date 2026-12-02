// The map: Middle-earth in pixel art, a world 3000 x 640 px seen through its block. Drag it to
// travel, or click the minimap in its bottom right corner; the view follows the hero whose terminal you focus.
//
// Every agent is a member of the Fellowship living in its home region (core/monde.js). It walks, at its
// own pace and along the road, to where its work is done, and plays the scene there (core/activite.js):
//   working  thinking → the fields · reading → a forest edge · web → a seeing-stone · editing → a
//            battle with orcs, goblins, wargs (a troll after failures) · commands → a mine ·
//            compacting → meditates on the spot · tests → a training dummy on the spot.
//            With no activity known (an agent without the hook), it walks the road of its region.
//   blocked  halts where it stands on a red ring, "!" over its head, "You shall not pass!"
//   done     walks to its region's hall (the Prancing Pony, Rivendell, Minas Tirith), "?" overhead
//   idle     walks back to its region's camp fire and sits down
// Around them the world lives (ui/vie.js). Day and night follow the clock. A hero's figure, its
// name plate and the Black Rider: ui/figure.js; the minimap: ui/minicarte.js; the chronicle: ui/chronique.js.
//
// The cast, creatures, effects, places and ground are this project's own pixel art (tools/compagnie.py,
// tools/bestiaire.py, tools/village.py, tools/terre.py).
// The ground (terre/*.png) is drawn by tools/terre.py.

import { div, image } from "gpui-kit";
import { h_flex } from "gpui-base";
import { host } from "../adapters/herdr.js";
import { P, TITRE, ART, txt, isNight, zoom } from "./kit.js";
import { hash } from "../core/hash.js";
import { WORLD, BRIDGE } from "../data/terre-data.js";
import { FALLS, VILLAGE } from "../data/village-data.js";
import { GESTES } from "../data/gestes-data.js";
import { Geste, cadres } from "./geste.js";
import { REGIONS, FIRES, BUILDINGS, Mobilite, roadAt } from "../core/monde.js";
import { Activites, POLL, TRAVEL } from "../core/activite.js";
import { paceOf } from "../core/metiers.js";
import { creature } from "./creatures.js";
import { hero, nazgul, plate } from "./figure.js";
import { minimap } from "./minicarte.js";
import { Chronique } from "./chronique.js";
import { vie, vieSig } from "./vie.js";
import { niveau } from "../core/quete.js";
import { companions } from "../core/aides.js";
import { t as tr, detectLang } from "./i18n.js";

const TICK = 100;
const PLATE_Z = 8;              // a hero's name is drawn this far in front of it: over the camp fire it sits just behind
const V =`${ART}/village`;

/** Place names: [i18n key, x, y]. @type {Array<[string, number, number]>} */
const LABELS = [
  ["comte", 300, 606], ["gue", 520, 318], ["lac", 290, 132], ["galgals", 520, 64], ["bois", 650, 14], ["pont", BRIDGE[0] - 60, BRIDGE[1] + 22],
  ["temple", 1222, 278], ["moria", 1548, 214], ["crocs", 1740, 8], ["fangorn", 1290, 612], ["tour", 1640, 470], ["rohan", 2066, 380],
  ["forge", 2350, 278], ["aube", 2730, 358],
];

const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);

export default class Carte {
  constructor(src) { /** @type {import("../core/ports.js").Source} */ this.src = src; }

  init(_p, cx) {
    detectLang(cx);
    this.W = 1400; this.H = 520;
    this.cam = null;
    /** a drag of the map, or of the minimap's frame (ui/minicarte.js)
     *  @type {{ x?: number, y?: number, cam?: { x: number, y: number }, mini?: { x: number, y: number, k: number, moved: boolean } } | null} */
    this.drag = null;
    this.night = host.props()?.nuit ?? isNight();
    this.mob = new Mobilite();
    this.act = new Activites(this.src, host);
    this.pos = {};
    this.gestes = new Map();          // address -> { key, entity }: the gesture views of the heroes at work
    this.chron = new Chronique(this.src);
    cx.timer.every(60000, (cx) => { const n = host.props()?.nuit ?? isNight(); if (n !== this.night) { this.night = n; cx.notify(); } });
    cx.timer.every(1500, () => this.src.keep());
    host.setPreview(false);                // a preview never outlives the map it was asked on
    // camera commands (keys in KEYS.json): the Shire and Bree, Rivendell and Isengard, Rohan and Gondor
    cx.spawn(async (cx) => {
      for (;;) {
        const c = await host.nextCommand();
        if (c === "levelup") { this.previewUp(); cx.notify(); continue; }
        // the light of each rank on every hero's gear in turn, then back to their own, to see them
        if (c === "gear") { this.gearShown = ((this.gearShown ?? 0) + 1) % 4; cx.notify(); continue; }
        if (c === "talents") { host.togglePreview(); cx.notify(); continue; }   // every talent shown, or back to their own
        if (c === "skill") { for (const a of this.src.agents()) if (a.status === "working") this.act.owed.set(a.address, Date.now()); cx.notify(); continue; }
        const to = { west: [480, 360], centre: [1450, 380], east: [2480, 380] }[c];
        if (to) { this.centerOn(to[0], to[1]); cx.notify(); }
      }
    });
    // what each hero is doing, for the chosen-hero card, at most once a second
    cx.timer.every(1000, () => {
      const s = JSON.stringify(this.pos);
      if (s !== this.posSent) { this.posSent = s; host.share("tdm.pos", this.pos); }
    });
  }

  clampCam(c) {
    return {
      x: Math.max(0, Math.min(Math.max(0, WORLD.w - this.W), c.x)),
      y: Math.max(0, Math.min(Math.max(0, WORLD.h - this.H), c.y)),
    };
  }

  centerOn(x, y) { this.cam = this.clampCam({ x: x - this.W / 2, y: y - this.H / 2 }); }

  /** Where every hero should be now: its group (a kind of place in its region) and its spot. */
  goals(units, t) {
    const taken = new Set();
    const want = units.map((u) => {
      const R = REGIONS[u.h.region] ?? REGIONS[1];
      const st = u.a.status;
      const sc = st === "working" ? this.act.scene(u.a.address) : null;
      let group, spots;
      if (st === "blocked") group = "halte";
      else if (st === "done") { group = `salle-${u.h.region}`; spots = R.salle; }
      else if (st === "working" && TRAVEL.has(sc)) { group = `${sc}-${u.h.region}`; spots = R[sc]; }
      else if (st === "working" && sc) group = "sur-place";      // meditating, testing: where it stands
      else if (st === "working") {
        // no activity known: walks its region's road, a new stretch every 40 s or so
        const leg = Math.floor((t + (u.h.seed % 40000)) / 40000);
        const [x0, x1] = R.route;
        group = `route-${u.h.region}-${leg}`;
        spots = [roadAt(x0 + (hash(`${u.a.address}:${leg}`) % (x1 - x0)))];
      } else { group = `feu-${u.h.region}`; spots = R.feu; }
      return { u, group, spots };
    });
    // a hero keeps its spot while it stays in the same group (no shuffling)
    const goal = new Map();
    for (const w of want) {
      const m = this.mob.mob.get(w.u.a.address);
      if (w.spots && m && m.group === w.group && !taken.has(m.goal.join())) { taken.add(m.goal.join()); goal.set(w.u.a.address, m.goal); }
    }
    for (const w of want) {
      if (!w.spots || goal.has(w.u.a.address)) continue;
      let g = w.spots.find((p) => !taken.has(p.join()));
      if (!g) { const k = taken.size; const b = w.spots[k % w.spots.length]; g = [b[0] + 20 * (1 + Math.floor(k / w.spots.length)), b[1] + 8]; }
      taken.add(g.join());
      goal.set(w.u.a.address, g);
    }
    return want.map((w) => ({ ...w, goal: goal.get(w.u.a.address) ?? null }));
  }

  /** Plays the light of a new level on the focused hero, to see it (`herdr-app do middle-earth.levelup`);
   *  nothing is gained. */
  previewUp() {
    const a = this.src.agents().find((x) => x.focused) ?? this.src.agents()[0];
    if (!a) return;
    const lv = niveau(this.src.sheet(this.src.hero(a.address, a.program, a.app).id).xp);
    this.act.quete.ups.set(a.address, { n: lv.n, rang: lv.rang, rose: false, at: Date.now(), told: true, preview: true });
    const p = this.pos[a.address];
    if (p) this.centerOn(p[0], p[1]);
  }

  /** The view playing these frames (GesteProps without `on`) for `id`, if it exists yet; it is
   *  asked for either way, and made by the frame timer. */
  vue(id, key, on, props, mode = "") {
    this.gestWant.set(id, { key, on, props, mode });
    const v = this.gestes.get(id);
    return v && v.key === key ? v.entity : null;
  }

  /** The gesture views wanted now: made and released here, from the frame timer (a view cannot be
   *  made while rendering), then the map is drawn once more to mount them. */
  syncGestes(cx) {
    let changed = false;
    for (const [addr, g] of this.gestes) {
      const w = this.gestWant.get(addr);
      // the same frames, played another way (off screen, a master stroke beginning or ending): the view is kept
      if (w && w.key === g.key) { if (w.on !== g.on || w.mode !== g.mode) { g.on = w.on; g.mode = w.mode; g.entity.set_props({ ...w.props, on: w.on }); } continue; }
      g.entity.release();
      this.gestes.delete(addr);
      changed = true;
    }
    for (const [addr, w] of this.gestWant) {
      if (this.gestes.has(addr)) continue;
      this.gestes.set(addr, { key: w.key, on: w.on, mode: w.mode, entity: cx.new(Geste, { ...w.props, on: w.on }) });
      changed = true;
    }
    if (changed) cx.notify();
  }

  /** One data timer; it redraws only when something visible changes: a frame of an on-screen
   *  hero or foe, a walker starting a new leg, a villager's step. */
  tick(cx, need) {
    if (need && !this.timer) {
      this.timer = cx.timer.every(TICK, (cx) => {
        if (!host.visible()) return;
        if (this.gestStale) { this.gestStale = false; this.syncGestes(cx); }
        if (this.strokeEnd && Date.now() >= this.strokeEnd) { this.strokeEnd = null; cx.notify(); return; }   // a master stroke is over
        const s = this.frameSig(Date.now());
        if (s !== this.sig) { this.sig = s; cx.notify(); }
      });
    } else if (!need && this.timer) { this.timer.cancel(); this.timer = null; }
  }

  frameSig(t) {
    let s = "";
    for (const a of this.anims ?? []) {
      const k = a.fps ? Math.floor(((t + a.ph) / 1000) * a.fps) % a.n : 0;
      const leg = a.m ? a.m.legs.findIndex((l) => t < l.t1) : -1;
      s += `${a.id}:${k}:${leg};`;
    }
    return s + (this.vieOn ? vieSig(t) : "");
  }

  fire(i, x, y, night, live) {
    const flame = (n, from, to) => image(`${ART}/effets/flamme-${n}.png`).id(`flamme-${i}-${n}`).absolute().left(14).top(-2).w(28).h(28)
      .opacity(n === "a" ? 1 : 0).when(live, (e) => e.loop("opacity", { from, to, period: 360 + i * 40, easing: "linear" }));
    return div().absolute().left(x - 28).top(y - 40).w(56).h(52)
      .child(div().id(`lueur-${i}`).absolute().left(-30).top(-14).w(116).h(78).rounded(58).bg("#ffb04a").opacity(night ? 0.3 : 0.12)
        .when(live, (e) => e.loop("opacity", { from: night ? 0.22 : 0.08, to: night ? 0.34 : 0.15, period: 700 + i * 90 })))
      .child(image(`${ART}/effets/feu-camp.png`).absolute().left(1).top(22).w(54).h(30))
      .child(flame("a", -6, 7)).child(flame("b", 7, -6));
  }

  render(cx) {
    const live = true;                // the map always moves (it had a switch once; `live` is what it froze)
    const t = live ? Date.now() : (this.frozen ??= Date.now());
    if (live) this.frozen = null;
    const night = this.night;
    const list = this.src.agents();
    const heroes = list.map((a) => ({ a, h: this.src.hero(a.address, a.program, a.app) }));
    // and a companion beside a hero for each subagent it sent (core/aides.js)
    const base = [...heroes, ...companions(heroes, (addr) => this.act.file(addr), host.lang())];
    // what each hero does: read every second while some agent works (core/activite.js)
    const need = this.act.watch(base, !live);
    if (need && !this.poller) this.poller = cx.timer.every(POLL, async (cx) => { if (await this.act.poll()) cx.notify(); });
    else if (!need && this.poller) { this.poller.cancel(); this.poller = null; }

    // bodies: goals, walks, positions, animations
    this.strokeEnd = null;            // when the first master stroke now playing is over (tick)
    const alive = new Set();
    const units = this.goals(base, t).map((w) => {
      const { u, group, goal } = w;
      const addr = u.a.address;
      alive.add(addr);
      const speed = u.h.small ? 30 : 42;                       // px/s: hobbits have short legs
      const R = REGIONS[u.h.region] ?? REGIONS[1];
      let m;
      if (group === "halte") m = this.mob.halt(addr, t) ?? this.mob.go(addr, R.feu[0], group, speed, t, live, R.feu[0]);
      else if (group === "sur-place") { m = this.mob.mob.get(addr) ?? this.mob.go(addr, R.feu[0], group, speed, t, live, R.feu[0]); }
      else m = this.mob.go(addr, goal, group, speed, t, live, R.feu[(hash(addr) % 4)]);
      if (m.legs.length && t >= m.legs[m.legs.length - 1].t1) m.legs = [];
      const p = this.mob.pos(m, t);
      const walking = Boolean(p.leg);
      const here = !walking && dist([p.x, p.y], m.goal) < 3;
      const scene = u.a.status === "working" ? this.act.scene(addr) : null;
      // the pose: two frames and their pace, mirrored when walking left; or, where the hero's trade
      // has one, a whole gesture frame by frame (tools/gestes.py)
      const st = u.a.status, there = here || group === "sur-place";
      // (it lowers its arm while a test's verdict shows: nobody strikes a dummy that lies on the ground)
      const usual = st === "working" && scene && there && !walking && !this.act.verdict(addr) ? this.act.gesture(addr, u.h, scene) : null;
      // its master stroke, while one plays (core/quete.js), takes the place of the gesture
      // (not at the rock or the heap its gesture draws beside it: they would vanish with the gesture)
      const stroke = usual && !usual.foot ? this.act.special(addr, t, GESTES[u.h.id]?.special) : null;
      const gest = usual, master = stroke === null ? null : GESTES[u.h.id].special;
      // a foe felled while it was on its way falls now that it is at its fight
      if (st === "working" && scene === "combat" && there && !walking) this.act.falls(addr, t);
      if (master) this.strokeEnd = Math.min(this.strokeEnd ?? Infinity, stroke + (master.n / master.fps) * 1000);
      let frames = ["still"], fps = 0;
      if (walking) frames = ["walk-a"];        // the walk plays in its own view (hero)
      else if (st === "blocked") frames = ["blocked"];
      else if (st === "done") frames = here ? ["done"] : ["still"];
      else if (st === "working") {
        if (gest) frames = [gest.name];            // the map shows the strip's first frame; the gesture view plays the rest
        else if (this.act.verdict(addr)) frames = ["still"];
        else if (scene && there) {
          if (scene === "foret") frames = ["still"];
          else if (scene === "medite") { frames = ["idle-a", "idle-b"]; fps = 1.2; }
          else if (scene === "palantir" && !["staff", "light", "book"].includes(u.h.item)) frames = ["still"];
          else { frames = ["work-a", "work-b"]; fps = 2.6; }
        }
      } else if (here) { frames = ["idle-a", "idle-b"]; fps = 1.3; }   // by the fire
      const pose = { frames, fps, mirror: walking && p.leg.b[0] - p.leg.a[0] < 0, gest, at: stroke, stroke: master, pace: usual && scene ? paceOf(u.h, scene, this.src.sheet(u.h.id), host.preview()) : 1 };
      return { ...u, m, leg: p.leg, x: p.x, y: p.y, walking, here: there, pose, scene: walking ? null : scene };
    });
    this.mob.keep(alive);
    if (live) this.chron.update(units, this.act);
    this.pos = Object.fromEntries(units.map((u) => [u.a.address, [Math.round(u.x / 8) * 8, Math.round(u.y / 8) * 8, u.walking ? "marche" : u.scene ?? u.a.status]]));

    // the camera: on the focused hero first, then it follows focus changes; the minimap moves it too
    const focused = units.find((u) => u.a.focused);
    if (!this.cam) { const f = focused ?? { x: this.W / 2, y: 360 }; this.centerOn(f.x, f.y); }
    if (focused && focused.a.address !== this.lastFocus) { this.lastFocus = focused.a.address; this.centerOn(focused.x, focused.y); }
    const cam = this.clampCam(this.cam);
    this.cam = cam;
    const offX = this.W > WORLD.w ? Math.round((this.W - WORLD.w) / 2) : -Math.round(cam.x);
    const offY = this.H > WORLD.h ? Math.round((this.H - WORLD.h) / 2) : -Math.round(cam.y);

    const ground = Array.from({ length: WORLD.tiles }, (_, i) =>
      image(`${ART}/terre/jour-${i}.png`).absolute().left(i * WORLD.tile).top(0).w(WORLD.tile + (i < WORLD.tiles - 1 ? 3 : 0)).h(WORLD.h));
    const seen = (x, y) => x > cam.x - 120 && x < cam.x + this.W + 120 && y > cam.y - 140 && y < cam.y + this.H + 140;
    this.gestWant = new Map();        // the gesture views this render asks for (vue)
    const things = BUILDINGS.map((b) => {
      const [w, h] = VILLAGE[b.k], sfx = night ? "-n" : "";
      const img = (x, y) => image(`${V}/${b.k}${sfx}.png`).absolute().left(x).top(y).w(w).h(h);
      // a waterfall falling frame by frame over its place, in a view of its own (ui/geste.js)
      const fall = FALLS[b.k];
      const view = fall && live ? this.vue(`eau-${b.k}`, `${b.k}${sfx}`, seen(b.x + w / 2, b.y - h / 2), {
        frames: cadres(`${V}/${b.k}-eau${sfx}.png`, fall.n, fall.w, fall.h, fall.x, fall.y),
        seq: Array.from({ length: fall.n }, (_, k) => k), fps: fall.fps, w, h, phase: 0 }) : null;
      return { z: b.y, el: view ? div().absolute().left(b.x).top(b.y - h).w(w).h(h).child(img(0, 0)).child(div().absolute().left(0).top(0).child(view)) : img(b.x, b.y - h) };
    });
    FIRES.forEach(([x, y], i) => things.push({ z: y - 6, el: this.fire(i, x, y, night, live) }));
    // what the frame timer watches: on-screen heroes (and their foes), walkers' legs
    this.anims = [];
    for (const u of units) {
      u.seen = seen(u.x, u.y);
      this.anims.push({ id: u.a.address, fps: u.seen ? u.pose.fps : 0, n: u.pose.frames.length, ph: u.h.seed % 997, m: u.m });
      if (u.seen && u.scene === "combat" && u.here) this.anims.push({ id: `foe-${u.a.address}`, fps: 8, n: 6, ph: u.h.seed % 997 });
    }
    this.vieOn = live;
    for (const u of units) {
      things.push({ z: u.y, el: hero(this, u, t, night, live, u.here) });
      things.push({ z: u.y + PLATE_Z, el: plate(this, u, t, live) });
      const c = live && u.a.status === "working"
        ? creature(this.act, u, night, u.here && !u.walking, t, (id, key, props, mode) => this.vue(id, key, u.seen, props, mode)) : null;
      if (c) things.push(c);
      const nz = u.a.status === "blocked" ? nazgul(this, u, night, live) : null;
      if (nz) things.push(nz);
    }
    if (live) things.push(...vie(t, night));
    this.gestStale = [...this.gestes].some(([id, g]) => { const w = this.gestWant.get(id); return !w || w.key !== g.key || w.on !== g.on || w.mode !== g.mode; })
      || [...this.gestWant.keys()].some((id) => !this.gestes.has(id));
    this.sig = this.frameSig(t);
    this.tick(cx, live);

    const labels = LABELS.map(([k, x, y]) => div().absolute().left(x).top(y).px(6).py(1).rounded(2)
      .bg("#22170fcc").border(1).border_color(P.goldLo)
      .font_family(TITRE).font_weight(700).text_size(12).text_color(P.cream).child(tr("places")[k]));

    // (a click on the minimap glides there; the map follows a drag at once)
    const dragging = Boolean(this.drag) && this.drag.mini?.moved !== false;
    const world = div().absolute().left(offX).top(offY).w(WORLD.w).h(WORLD.h)
      .transition("left", { duration: dragging ? 16 : 420, easing: "ease-out" })
      .transition("top", { duration: dragging ? 16 : 420, easing: "ease-out" })
      .children(ground)
      .when(night, (el) => el.child(div().absolute().left(0).top(0).w(WORLD.w).h(WORLD.h).bg("#0b1430").opacity(0.5)))
      .children(labels)
      .children(things.sort((p, q) => p.z - q.z).map((x) => x.el));

    return div().id("carte").size_full().relative().overflow_hidden().bg("#2c4a22")
      .on_size_change((size, cx) => {
        const z = zoom();
        const w = Math.round(size.width / z), h = Math.round(size.height / z);
        if (w !== this.W || h !== this.H) {
          const c = this.cam ? { x: this.cam.x + this.W / 2, y: this.cam.y + this.H / 2 } : null;
          this.W = w; this.H = h;
          if (c) this.centerOn(c.x, c.y);
          cx.notify();
        }
      })
      .on_mouse_down("left", (e) => { this.drag = { x: e.position?.x ?? 0, y: e.position?.y ?? 0, cam: { ...cam } }; })
      .on_window_mouse_move((e, cx) => {
        if (!this.drag) return;
        if (e.pressed_button !== "left") { this.drag = null; return; }
        const z = zoom(), m = this.drag.mini;
        if (m) { m.moved = true; this.centerOn(((e.position?.x ?? 0) - m.x) / z / m.k, ((e.position?.y ?? 0) - m.y) / z / m.k); }
        else this.cam = this.clampCam({
          x: this.drag.cam.x - ((e.position?.x ?? 0) - this.drag.x) / z,
          y: this.drag.cam.y - ((e.position?.y ?? 0) - this.drag.y) / z,
        });
        cx.notify();
      })
      .on_window_mouse_up("left", () => { this.drag = null; })
      .child(world)
      .when(Boolean(this.chron.view()), (el) => el.child(this.chron.view()))
      .when(this.W >= 600, (el) => el.child(minimap(this, units, cam)))
      .when(units.length === 0, (el) => el.child(h_flex().absolute().left(0).right(0).top(Math.round(this.H * 0.42)).justify_center()
        .child(div().px(14).py(6).bg("#22170fe6").border(1).border_color(P.gold).rounded(2)
          .child(txt(tr("empty"), 14, P.cream, 700)))))
      .child(div().absolute().right(12).top(10).px(6).rounded(2).bg("#22170fcc")
        .child(txt(`✥  ${tr("drag")}`, 11, P.muted, 700)))
      .child(div().absolute().left(0).top(0).right(0).bottom(0).border(3).border_color(P.leatherHi))
      .child(div().absolute().left(3).top(3).right(3).bottom(3).border(1).border_color(P.goldLo));
  }
}

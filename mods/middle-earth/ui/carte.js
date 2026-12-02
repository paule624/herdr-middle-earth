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
// Around them the world lives (vie.js). Day and night follow the clock.
//
// The cast, creatures, effects, places and ground are this project's own pixel art (tools/compagnie.py,
// tools/bestiaire.py, tools/village.py, tools/terre.py).
// The ground (terre/*.png) is drawn by tools/terre.py.

import { div, image } from "gpui-kit";
import { h_flex } from "gpui-base";
import { host } from "../adapters/herdr.js";
import { P, TITRE, ART, TONE, txt, heroLine, isNight, zoom } from "./kit.js";
import { hash } from "../core/hash.js";
import { CREATURES } from "../data/bestiaire-data.js";
import { WORLD, BRIDGE } from "../data/terre-data.js";
import { VILLAGE } from "../data/village-data.js";
import { GESTES, NIVEAU } from "../data/gestes-data.js";
import { Geste, cadres, cell } from "./geste.js";
import { REGIONS, FIRES, BUILDINGS, Mobilite, roadAt } from "../core/monde.js";
import { Activites, POLL, TRAVEL } from "../core/activite.js";
import { paceOf } from "../core/metiers.js";
import { layers } from "./effets.js";
import { creature } from "./creatures.js";
import { vie, vieSig } from "./vie.js";
import { GEAR_TRAIL, niveau } from "../core/quete.js";
import { t as tr, detectLang } from "./i18n.js";

const TICK = 100;
const NAZGUL_AFTER = 120_000;   // a hero blocked this long draws a Black Rider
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
    this.night = host.props()?.nuit ?? isNight();
    this.mob = new Mobilite();
    this.act = new Activites(this.src, host);
    this.pos = {};
    this.prev = null;                 // address -> status, for the chronicle
    this.seen = new Map();            // address -> { felled, commitT, pushT } already told
    this.blockedSince = new Map();
    this.gestes = new Map();          // address -> { key, entity }: the gesture views of the heroes at work
    this.log = this.src.journal.load();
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

  /** An element at a hero's feet, with nothing in it yet. */
  feet(key, u, t, live) {
    // the feet point goes to the end of the current leg, natively, over the leg's remaining time:
    // no redraw is needed for the walk itself (always declared: GPUI animates only changes made
    // after the transition exists)
    const to = u.leg && live ? u.leg.b : [u.x, u.y];
    const dur = u.leg && live ? Math.max(16, u.leg.t1 - t) : 16;
    return div().id(key).absolute().left(Math.round(to[0])).top(Math.round(to[1])).w(0).h(0)
      .transition("left", { duration: dur, easing: "linear" })
      .transition("top", { duration: dur, easing: "linear" });
  }

  /** A hero's name and level under its feet: an element of its own, which walks with it and is drawn a little in front (PLATE_Z). */
  plate(u, t, live) {
    const { a, h } = u;
    const lv = niveau(this.src.sheet(h.id).xp), badge = CREATURES._effets[`rang-${lv.rang}`];
    return this.feet(`nom-${a.address}`, u, t, live).child(h_flex().absolute().left(-75).top(6).w(150).justify_center()
      .child(h_flex().gap(4).items_center().px(5).rounded(2).bg("#22170fd9").border(1).border_color(a.focused ? P.goldHi : P.goldLo)
        .font_family(TITRE).font_weight(700).text_size(11).text_color(a.focused ? P.goldHi : P.cream)
        .when(Boolean(badge), (e) => e.child(image(`${ART}/effets/rang-${lv.rang}.png`).flex_none().w(Math.round(badge.w / 2)).h(Math.round(badge.h / 2))))
        .child(div().child(h.name))
        .child(div().text_color(P.gold).child(String(lv.n)))));
  }

  /** One hero: rings, sprite frames (all stacked, one shown), markers, scene effects, hit box. */
  hero(u, t, night, live, here) {
    const { a, h } = u;
    const { frames, fps, mirror, gest } = u.pose;
    // a gesture, and the walk, play in a view of their own (geste.js); until it exists the first frame stands in
    let view = null;
    if (live && (gest || u.walking)) {
      const g = `${u.pose.mirror ? "-g" : ""}${night ? "-n" : ""}`, c = `${ART}/compagnie/${h.id}`;
      // the frames of the hero's master stroke (core/quete.js) are kept in the same view, behind the
      // gesture's: they are loaded before they are wanted, and the view is not remade when the
      // stroke begins. It plays once from that moment, its last frame held until the gesture is back.
      const sp = gest ? GESTES[h.id].special ?? null : null;
      const file = (name) => `${ART}/gestes/${h.id}/${name}${night ? "-n" : ""}.png`;
      const stroke = gest ? u.pose.stroke : null;
      // a ranked hero's gear takes a light, which rides its point through the gesture (core/quete.js)
      const rang = this.gearShown || niveau(this.src.sheet(h.id).xp).rang;
      const tips = (g, dx, dy) => (g.tip ? g.tip.map((v, i) => (v < 0 ? -1 : v + (i % 2 ? dy : dx))) : Array(g.n * 2).fill(-1));
      const suit = gest && rang > 0 && (gest.tip || sp?.tip)
        ? { src: `${ART}/effets/enchant-${rang}.png`, size: CREATURES._effets[`enchant-${rang}`].w, trail: GEAR_TRAIL[rang],
          pts: [...tips(gest, 0, 0), ...(sp ? tips(sp, gest.ax - sp.ax, gest.ay - sp.ay) : [])] }
        : undefined;
      view = gest
        ? this.vue(a.address, `${h.id}:${gest.name}:${night}`, u.seen, {
          frames: [
            ...cadres(file(gest.name), gest.n, gest.w, gest.h),
            ...(sp ? cadres(file(sp.name), sp.n, sp.w, sp.h, gest.ax - sp.ax, gest.ay - sp.ay) : []),
          ],
          seq: stroke ? Array.from({ length: stroke.n + 10 }, (_, i) => gest.n + Math.min(i, stroke.n - 1)) : Array.from({ length: gest.n }, (_, i) => i),
          fps: stroke ? stroke.fps : gest.fps * u.pose.pace, w: gest.w, h: gest.h, phase: stroke ? -u.pose.at : h.seed % 997, suit },
        `${u.pose.at ?? ""}:${rang}:${u.pose.pace}`)
        // the walk: a leg, both feet down, the other leg, both feet down
        : this.vue(a.address, `${h.id}:marche:${g}`, u.seen, {
          frames: ["walk-a", "still", "walk-b"].map((f) => ({ src: `${c}/${f}${g}.png`, x: 0, y: 0, w: 72, h: 72 })),
          seq: [0, 1, 2, 1], fps: 8, w: 72, h: 72, phase: h.seed % 997 });
    }
    // the cast's figures: 24 art px shown at 72 px (3 px per pixel, like the ground), feet at the bottom
    const w = 72, hh = 72, ax = 36, ay = 70, sc = h.small ? 0.8 : 1;
    // a gesture's frames are wider (the swing, what it strikes, the sparks): their own box and feet point
    const fw = gest?.w ?? w, fh = gest?.h ?? hh, fax = gest?.ax ?? ax, fay = gest?.ay ?? ay;
    const k = live && u.seen && fps ? Math.floor(((t + (h.seed % 997)) / 1000) * fps) % frames.length : 0;
    const sfx = `${mirror && !gest ? "-g" : ""}${night ? "-n" : ""}`;
    const dir = `${ART}/${gest ? "gestes" : "compagnie"}/${h.id}`;
    const st = a.status;
    const head = -ay + (h.small ? 18 : 4);
    const id = a.address;
    const lp = (el, fn) => (live ? fn(el) : el);

    let el = this.feet(`u-${id}`, u, t, live);
    // a soft shadow under the feet
    el = el.child(div().absolute().left(-Math.round(16 * sc)).top(-4).w(Math.round(32 * sc)).h(8).rounded(8).bg("#00000033"));
    if (gest?.foot) el = el.child(div().absolute().left(gest.foot[0]).top(-3).w(gest.foot[1] - gest.foot[0]).h(8).rounded(8).bg("#00000033"));
    // the quest (core/quete.js): the level by the name, the rank's ring at the feet, the burst of a new level
    const lv = niveau(this.src.sheet(h.id).xp);
    const up = this.act.quete.up(id) ?? this.src.showcase(id, t);
    // the light of a new level, frame by frame from the moment it was reached (tools/gestes.py): one
    // layer behind the hero, one in front; the last frame is empty and is held until the light goes
    const light = (layer) => {
      if (!up || !live) return null;
      const v = this.vue(`niv-${layer}-${id}`, `niv:${up.at}`, u.seen, {
        frames: cadres(`${ART}/effets/niveau/${layer}.png`, NIVEAU.n, NIVEAU.w, NIVEAU.h),
        seq: Array.from({ length: NIVEAU.n + 15 }, (_, i) => Math.min(i, NIVEAU.n - 1)), fps: NIVEAU.fps, w: NIVEAU.w, h: NIVEAU.h, phase: -up.at });
      return v ? div().absolute().left(-NIVEAU.ax).top(-NIVEAU.ay).w(NIVEAU.w).h(NIVEAU.h).child(v) : null;
    };
    const under = light("dessous"), over = light("dessus");
    if (lv.rang > 0) el = el.child(lp(image(`${ART}/effets/aura-${lv.rang}.png`).id(`aura-${id}`).absolute().left(-21).top(-9).w(42).h(18).opacity(0.85),
      (e) => (lv.rang === 3 ? e.loop("opacity", { from: 0.5, to: 1, period: 1400 }) : e)));
    if (under) el = el.child(under);
    if (a.focused) el = el.child(image(`${ART}/effets/ring-selected.png`).absolute().left(-30).top(-17).w(60).h(33));
    if (st === "blocked") el = el.child(lp(image(`${ART}/effets/ring-blocked.png`).id(`rb-${id}`).absolute().left(-30).top(-17).w(60).h(33), (e) => e.loop("opacity", { from: 0.25, to: 1, period: 480 })));
    if (st === "done" && here) el = el.child(lp(image(`${ART}/effets/ring-done.png`).id(`rd-${id}`).absolute().left(-30).top(-17).w(60).h(33), (e) => e.loop("opacity", { from: 0.45, to: 1, period: 1100 })));
    el = el.child(view ? div().absolute().left(-fax).top(-fay).w(fw).h(fh).child(view)
      : gest ? div().absolute().left(-fax).top(-fay).child(cell(`${dir}/${gest.name}${sfx}.png`, 0, gest.n, fw, fh))
      : div().absolute().left(-fax).top(-fay).w(fw).h(fh)
        .children(frames.map((f, i) => image(`${dir}/${f}${sfx}.png`).absolute().left(0).top(0).w(fw).h(fh).opacity(i === k ? 1 : 0))));
    if (over) el = el.child(over);
    if (st === "blocked") {
      el = el.child(lp(image(`${ART}/effets/m-blocked.png`).id(`mb-${id}`).absolute().left(-12).top(head - 42).w(24).h(39),
        (e) => e.loop("top", { from: head - 42, to: head - 50, period: 500 })));
      el = el.child(div().id(`cri-${id}`).absolute().left(18).top(head - 4).h(22).px(6).rounded(3).bg(P.parchHi).border(1).border_color(P.leatherHi)
        .flex().items_center().whitespace_nowrap().font_family(TITRE).font_weight(700).text_size(12).text_color(P.red)
        .when(live, (e) => e.frames(tr("help"), 1100)).when(!live, (e) => e.child(tr("help")[1])));
    }
    if (st === "done" && here) {
      el = el.child(lp(image(`${ART}/effets/m-done.png`).id(`md-${id}`).absolute().left(-14).top(head - 42).w(27).h(39),
        (e) => e.loop("top", { from: head - 40, to: head - 48, period: 900 })));
    }
    if (st === "idle" && here && live) {
      el = el.child(image(`${ART}/effets/z.png`).id(`z-${id}`).absolute().left(12).top(head).w(15).h(15)
        .loop("top", { from: head + 10, to: head - 14, period: 2600 }).loop("opacity", { from: 1, to: 0, period: 2600 }));
    }
    if (live && st === "working") el = el.children(layers(this.act, { a, h, x: u.x, y: u.y }, head, night, here));
    if (up) el = el.child(h_flex().id(`nivt-${id}`).absolute().left(-75).top(head - 30).w(150).justify_center()
      .when(live, (e) => e.loop("top", { from: head - 24, to: head - 38, period: 700 }))
      .child(div().px(6).rounded(2).bg("#22170fee").border(1).border_color(P.goldHi)
        .font_family(TITRE).font_weight(700).text_size(12).text_color(P.goldHi).whitespace_nowrap().child(tr("levelUp", up.n))));
    const doing = u.scene ? tr("doing")[u.scene] : u.walking ? tr("doing").marche : tr("status")[st];
    el = el.child(div().id(`clic-${id}`).absolute().left(-ax).top(-ay).w(w).h(hh + 20).cursor_pointer()
      .tooltip(`${heroLine(h)} · ${tr("ranks")[lv.rang]}, ${tr("lvl")} ${lv.n} · ${doing ?? ""}${a.tab_name ? ` · ${a.tab_name}` : ""}`)
      .on_mouse_down("left", (_e, cx) => cx.stop_propagation())
      .on_click(() => this.src.act("agent.focus", { terminal: a.address })));
    return el;
  }

  /** Adds a line to the chronicle (newest first, 40 kept, saved between sessions). */
  tell(text, kind) {
    this.log.unshift({ at: Date.now(), text, kind });
    this.log = this.log.slice(0, 40);
    this.src.journal.save(this.log);
  }

  /** What happened since the last render, told as the chronicle tells it. */
  chronicle(units) {
    const now = Date.now();
    const cur = new Map(units.map((u) => [u.a.address, u.a.status]));
    if (this.prev) {
      for (const u of units) {
        const was = this.prev.get(u.a.address), st = u.a.status, n = u.h.name;
        if (was === undefined) { this.tell(tr("chron").joins(n), "idle"); continue; }
        if (was === st) continue;
        if (st === "working") this.tell(tr("chron").sets(n, u.a.tab_name), "working");
        else if (st === "done") this.tell(tr("chron").done(n), "done");
        else if (st === "blocked") this.tell(tr("chron").help(n), "blocked");
      }
      for (const [addr] of this.prev) if (!cur.has(addr)) this.tell(tr("chron").leaves(), "idle");
    }
    this.prev = cur;
    for (const g of this.act.quete.news.splice(0)) {            // the talents just gained
      const u = units.find((x) => x.a.address === g.addr);
      if (u) this.tell(tr("chron").talent(u.h.name, tr("nodes")[g.branch][g.node], tr("branches")[g.branch]), "done");
    }
    for (const u of units) {
      const addr = u.a.address, s = this.act.file(addr), h = this.act.hits.get(addr);
      const k = this.seen.get(addr) ?? { felled: 0, commitT: s?.commitT ?? 0, pushT: s?.pushT ?? 0 };
      for (const f of h?.felled ?? []) if (f.at > k.felled) { k.felled = f.at; this.tell(tr("chron").felled(u.h.name, tr("foeA")[f.species] ?? f.species), f.species === "troll" ? "blocked" : "working"); }
      if (s?.commitT && s.commitT > k.commitT && now - s.commitT < 60_000) { k.commitT = s.commitT; this.tell(tr("chron").sealed(u.h.name), "done"); }
      if (s?.pushT && s.pushT > k.pushT && now - s.pushT < 60_000) { k.pushT = s.pushT; this.tell(tr("chron").eagle(u.h.name), "done"); }
      const up = this.act.quete.up(addr);
      if (up && !up.preview && up.at > (k.up ?? 0)) {
        if (up.learned) this.tell(tr("chron").learns(u.h.name, tr("skills")[u.h.item]), "done");
        k.up = up.at; this.tell(up.rose ? tr("chron").rank(u.h.name, tr("ranks")[up.rang], tr("perks")[up.rang]) : tr("chron").level(u.h.name, up.n), "done"); }
      this.seen.set(addr, k);
      // the Black Rider's clock
      if (u.a.status === "blocked") { if (!this.blockedSince.has(addr)) { this.blockedSince.set(addr, now - this.src.blockedFor); } }
      else this.blockedSince.delete(addr);
      const since = this.blockedSince.get(addr);
      if (since && now - since > NAZGUL_AFTER && !k.nazgul) { k.nazgul = true; this.tell(tr("chron").nazgul(u.h.name), "blocked"); }
      if (!since) k.nazgul = false;
    }
  }

  /** A Black Rider (the wraith, darkened) circling a hero blocked too long. */
  nazgul(u, night, live) {
    const since = this.blockedSince.get(u.a.address);
    if (!since || Date.now() - since < NAZGUL_AFTER) return null;
    const D = CREATURES.spectre?.pret;
    if (!D) return null;
    const x = Math.round(u.x - 76), y = Math.round(u.y + 2);
    return { z: y, el: div().id(`nazgul-${u.a.address}`).absolute().left(x).top(y).w(0).h(0)
      .when(live, (e) => e.loop("left", { from: x - 26, to: x + 6, period: 5200 }))
      .child(div().absolute().left(-30).top(-12).w(60).h(22).rounded(11).bg("#000000").opacity(0.35))
      .child(image(`${ART}/bestiaire/spectre/pret-g${night ? "-n" : ""}.png`).id(`nz-${u.a.address}`).absolute().left(-D.ax).top(-D.ay).w(D.w).h(D.h).opacity(0.9)
        .when(live, (e) => e.loop("opacity", { from: 0.55, to: 0.95, period: 1600 })))
      .child(div().absolute().left(-40).top(-D.ay - 22).w(80).flex().justify_center()
        .child(div().px(4).rounded(2).bg("#120a14dd").border(1).border_color("#5a2030").font_family(TITRE).font_weight(700).text_size(10).text_color("#e08a8a").child(tr("nazgul")))) };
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

  /** The minimap, bottom right of the map: all of Middle-earth, its halls, the heroes in their
   *  status' colour, and a gold frame on what the map shows. Click it to travel, or drag the frame.
   *  Half transparent until the pointer is over it. */
  minimap(units, cam) {
    const mw = Math.max(150, Math.min(220, this.W - 380 - 60)), k = mw / WORLD.w, mh = Math.round(WORLD.h * k);
    // half seen through, so that it hides nothing of the map; whole under the pointer and while its frame is dragged
    return div().id("minicarte-cadre").absolute().right(12).bottom(12).p(3).rounded(3).bg("#1a120ce0").border(1).border_color(P.goldLo)
      .opacity(this.drag?.mini ? 1 : 0.5).hover((el) => el.opacity(1))
      .child(div().id("minicarte").relative().w(mw).h(mh).cursor_pointer().overflow_hidden()
        .on_mouse_down("left", (e, cx) => {
          cx.stop_propagation();                                 // not the start of a drag of the map
          const z = zoom(), lx = e.local_position?.x ?? 0, ly = e.local_position?.y ?? 0;
          this.centerOn(lx / z / k, ly / z / k);
          // the frame then follows the pointer until the button is let go, even off the minimap
          this.drag = { mini: { x: (e.position?.x ?? 0) - lx, y: (e.position?.y ?? 0) - ly, k, moved: false } };
          cx.notify();
        })
        .child(image(`${ART}/terre/minicarte.png`).absolute().left(0).top(0).w(mw).h(mh))
        .children(BUILDINGS.filter((b) => !["puits", "panneau", "etal1", "etal2"].includes(b.k)).map((b) => {
          const [bw, bh] = VILLAGE[b.k];
          return div().absolute().left(Math.round((b.x + bw / 2) * k) - 2).top(Math.round((b.y - bh / 3) * k) - 2)
            .w(5).h(5).bg(P.goldHi).border(1).border_color(P.leatherLo);
        }))
        .children(units.map((u) => div().absolute().left(Math.round(u.x * k) - 2).top(Math.round(u.y * k) - 4)
          .w(5).h(5).rounded(3).bg(TONE[u.a.status] ?? P.dim).border(1).border_color(u.a.focused ? P.goldHi : "#000000aa")))
        .child(div().absolute().left(Math.round(cam.x * k)).top(Math.round(cam.y * k))
          .w(Math.min(mw, Math.round(this.W * k))).h(Math.min(mh, Math.round(this.H * k))).border(1).border_color(P.goldHi)));
  }

  /** The chronicle, bottom left of the map: the last lines, fading with age. */
  chronicleView() {
    const lines = this.log.slice(0, 4);
    if (!lines.length) return null;
    const TONE_C = { working: "#9fd48a", blocked: "#f0a090", done: "#f2c25a", idle: "#cbb68c" };
    const hhmm = (t) => { const d = new Date(t); return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`; };
    return div().absolute().left(12).bottom(12).w(380).px(10).py(7).rounded(3).bg("#1a120ce0").border(1).border_color(P.goldLo)
      .child(div().font_family(TITRE).font_weight(700).text_size(11).text_color(P.gold).pb(3).child(tr("chronicle")))
      .children(lines.map((l, i) => h_flex().gap(6).opacity(1 - i * 0.2)
        .child(div().flex_none().font_family(TITRE).text_size(10).text_color(P.dim).child(hhmm(l.at)))
        .child(div().flex_1().min_w(0).truncate().font_family("Alegreya Sans").font_weight(700).text_size(12).text_color(TONE_C[l.kind] ?? P.cream).child(l.text))));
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
    const base = list.map((a) => ({ a, h: this.src.hero(a.address, a.program, a.app) }));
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
    if (live) this.chronicle(units);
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
    const things = BUILDINGS.map((b) => {
      const [w, h] = VILLAGE[b.k];
      return { z: b.y, el: image(`${V}/${b.k}${night ? "-n" : ""}.png`).absolute().left(b.x).top(b.y - h).w(w).h(h) };
    });
    FIRES.forEach(([x, y], i) => things.push({ z: y - 6, el: this.fire(i, x, y, night, live) }));
    // what the frame timer watches: on-screen heroes (and their foes), walkers' legs
    const seen = (x, y) => x > cam.x - 120 && x < cam.x + this.W + 120 && y > cam.y - 140 && y < cam.y + this.H + 140;
    this.anims = [];
    for (const u of units) {
      u.seen = seen(u.x, u.y);
      this.anims.push({ id: u.a.address, fps: u.seen ? u.pose.fps : 0, n: u.pose.frames.length, ph: u.h.seed % 997, m: u.m });
      if (u.seen && u.scene === "combat" && u.here) this.anims.push({ id: `foe-${u.a.address}`, fps: 8, n: 6, ph: u.h.seed % 997 });
    }
    this.gestWant = new Map();        // the gesture views this render asks for (vue)
    this.vieOn = live;
    for (const u of units) {
      things.push({ z: u.y, el: this.hero(u, t, night, live, u.here) });
      things.push({ z: u.y + PLATE_Z, el: this.plate(u, t, live) });
      const c = live && u.a.status === "working"
        ? creature(this.act, u, night, u.here && !u.walking, t, (id, key, props, mode) => this.vue(id, key, u.seen, props, mode)) : null;
      if (c) things.push(c);
      const nz = u.a.status === "blocked" ? this.nazgul(u, night, live) : null;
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
      .when(Boolean(this.chronicleView()), (el) => el.child(this.chronicleView()))
      .when(this.W >= 600, (el) => el.child(this.minimap(units, cam)))
      .when(units.length === 0, (el) => el.child(h_flex().absolute().left(0).right(0).top(Math.round(this.H * 0.42)).justify_center()
        .child(div().px(14).py(6).bg("#22170fe6").border(1).border_color(P.gold).rounded(2)
          .child(txt(tr("empty"), 14, P.cream, 700)))))
      .child(div().absolute().right(12).top(10).px(6).rounded(2).bg("#22170fcc")
        .child(txt(`✥  ${tr("drag")}`, 11, P.muted, 700)))
      .child(div().absolute().left(0).top(0).right(0).bottom(0).border(3).border_color(P.leatherHi))
      .child(div().absolute().left(3).top(3).right(3).bottom(3).border(1).border_color(P.goldLo));
  }
}

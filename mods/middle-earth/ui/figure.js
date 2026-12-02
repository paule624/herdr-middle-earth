// A hero on the map: an element at its feet that walks with it, its figure (a pose, the walk or a
// gesture played frame by frame, ui/geste.js), its rings, what it says, the effects of its work
// (ui/effets.js), its name plate drawn a little in front, and the Black Rider circling a hero
// blocked too long. Each takes the map (ui/carte.js): its source, its activities, its gesture views.

import { div, image } from "gpui-kit";
import { h_flex } from "gpui-base";
import { P, TITRE, ART, heroLine } from "./kit.js";
import { CREATURES } from "../data/bestiaire-data.js";
import { GESTES, NIVEAU } from "../data/gestes-data.js";
import { cadres, cell } from "./geste.js";
import { layers } from "./effets.js";
import { NAZGUL_AFTER } from "./chronique.js";
import { GEAR_TRAIL, niveau } from "../core/quete.js";
import { t as tr } from "./i18n.js";

/** @typedef {import("./carte.js").default} Carte */

/** An element at a hero's feet, with nothing in it yet. @param {Carte} m */
export function feet(m, key, u, t, live) {
  // the feet point goes to the end of the current leg, natively, over the leg's remaining time:
  // no redraw is needed for the walk itself (always declared: GPUI animates only changes made
  // after the transition exists)
  const to = u.leg && live ? u.leg.b : [u.x, u.y];
  const dur = u.leg && live ? Math.max(16, u.leg.t1 - t) : 16;
  return div().id(key).absolute().left(Math.round(to[0])).top(Math.round(to[1])).w(0).h(0)
    .transition("left", { duration: dur, easing: "linear" })
    .transition("top", { duration: dur, easing: "linear" });
}

/** A hero's name and level under its feet: an element of its own, which walks with it and is drawn a little in front (PLATE_Z). @param {Carte} m */
export function plate(m, u, t, live) {
  const { a, h } = u;
  const lv = niveau(m.src.sheet(h.id).xp), badge = CREATURES._effets[`rang-${lv.rang}`];
  return feet(m, `nom-${a.address}`, u, t, live).child(h_flex().absolute().left(-75).top(6).w(150).justify_center()
    .child(h_flex().gap(4).items_center().px(5).rounded(2).bg("#22170fd9").border(1).border_color(a.focused ? P.goldHi : P.goldLo)
      .font_family(TITRE).font_weight(700).text_size(11).text_color(a.focused ? P.goldHi : P.cream)
      .when(Boolean(badge), (e) => e.child(image(`${ART}/effets/rang-${lv.rang}.png`).flex_none().w(Math.round(badge.w / 2)).h(Math.round(badge.h / 2))))
      .child(div().child(h.name))
      .child(div().text_color(P.gold).child(String(lv.n)))));
}

/** One hero: rings, sprite frames (all stacked, one shown), markers, scene effects, hit box. @param {Carte} m */
export function hero(m, u, t, night, live, here) {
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
    const rang = m.gearShown || niveau(m.src.sheet(h.id).xp).rang;
    const tips = (g, dx, dy) => (g.tip ? g.tip.map((v, i) => (v < 0 ? -1 : v + (i % 2 ? dy : dx))) : Array(g.n * 2).fill(-1));
    const suit = gest && rang > 0 && (gest.tip || sp?.tip)
      ? { src: `${ART}/effets/enchant-${rang}.png`, size: CREATURES._effets[`enchant-${rang}`].w, trail: GEAR_TRAIL[rang],
        pts: [...tips(gest, 0, 0), ...(sp ? tips(sp, gest.ax - sp.ax, gest.ay - sp.ay) : [])] }
      : undefined;
    view = gest
      ? m.vue(a.address, `${h.id}:${gest.name}:${night}`, u.seen, {
        frames: [
          ...cadres(file(gest.name), gest.n, gest.w, gest.h),
          ...(sp ? cadres(file(sp.name), sp.n, sp.w, sp.h, gest.ax - sp.ax, gest.ay - sp.ay) : []),
        ],
        seq: stroke ? Array.from({ length: stroke.n + 10 }, (_, i) => gest.n + Math.min(i, stroke.n - 1)) : Array.from({ length: gest.n }, (_, i) => i),
        fps: stroke ? stroke.fps : gest.fps * u.pose.pace, w: gest.w, h: gest.h, phase: stroke ? -u.pose.at : h.seed % 997, suit },
      `${u.pose.at ?? ""}:${rang}:${u.pose.pace}`)
      // the walk: a leg, both feet down, the other leg, both feet down
      : m.vue(a.address, `${h.id}:marche:${g}`, u.seen, {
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

  let el = feet(m, `u-${id}`, u, t, live);
  // a soft shadow under the feet
  el = el.child(div().absolute().left(-Math.round(16 * sc)).top(-4).w(Math.round(32 * sc)).h(8).rounded(8).bg("#00000033"));
  if (gest?.foot) el = el.child(div().absolute().left(gest.foot[0]).top(-3).w(gest.foot[1] - gest.foot[0]).h(8).rounded(8).bg("#00000033"));
  // the quest (core/quete.js): the level by the name, the rank's ring at the feet, the burst of a new level
  const lv = niveau(m.src.sheet(h.id).xp);
  const up = m.act.quete.up(id) ?? m.src.showcase(id, t);
  // the light of a new level, frame by frame from the moment it was reached (tools/gestes.py): one
  // layer behind the hero, one in front; the last frame is empty and is held until the light goes
  const light = (layer) => {
    if (!up || !live) return null;
    const v = m.vue(`niv-${layer}-${id}`, `niv:${up.at}`, u.seen, {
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
  if (live && st === "working") el = el.children(layers(m.act, { a, h, x: u.x, y: u.y }, head, night, here));
  if (up) el = el.child(h_flex().id(`nivt-${id}`).absolute().left(-75).top(head - 30).w(150).justify_center()
    .when(live, (e) => e.loop("top", { from: head - 24, to: head - 38, period: 700 }))
    .child(div().px(6).rounded(2).bg("#22170fee").border(1).border_color(P.goldHi)
      .font_family(TITRE).font_weight(700).text_size(12).text_color(P.goldHi).whitespace_nowrap().child(tr("levelUp", up.n))));
  const doing = u.scene ? tr("doing")[u.scene] : u.walking ? tr("doing").marche : tr("status")[st];
  el = el.child(div().id(`clic-${id}`).absolute().left(-ax).top(-ay).w(w).h(hh + 20).cursor_pointer()
    .tooltip(`${heroLine(h)} · ${tr("ranks")[lv.rang]}, ${tr("lvl")} ${lv.n} · ${doing ?? ""}${a.tab_name ? ` · ${a.tab_name}` : ""}`)
    .on_mouse_down("left", (_e, cx) => cx.stop_propagation())
    .on_click(() => m.src.act("agent.focus", { terminal: a.helps ?? a.address })));      // a companion: its hero's
  return el;
}

/** A Black Rider (the wraith, darkened) circling a hero blocked too long. @param {Carte} m */
export function nazgul(m, u, night, live) {
  const since = m.chron.blockedSince.get(u.a.address);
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

// The effects hung from a hero at its work (core/activite.js decides the scene): "· · ·" while it
// thinks, clods and sparks where no gesture draws them, the gifts of a trade's second talent (gold
// in the rock, flowers, a bull's-eye, a second halo), ravens over the forest's edge, the seeing-stone,
// the runes of a hero meditating, a will-o'-the-wisp per running subagent, a wax seal on a git
// commit, an eagle flying east on a git push, the verdict of a test run, "Ouch!" on a failed tool.

import { div, image } from "gpui-kit";
import { P, TITRE, ART } from "../kit.js";
import { hash } from "../core/hash.js";
import { CREATURES } from "../data/bestiaire-data.js";
import { GESTES } from "../data/gestes-data.js";
import { RESULT } from "../core/activite.js";
import { TRADES, faceOf } from "../core/metiers.js";
import { knows } from "../core/quete.js";
import { t as tr } from "../i18n.js";

const CRE = `${ART}/bestiaire`;
const FX = `${ART}/effets`;

/** Effects hung from a hero's feet point. `here` = arrived at its scene's place. */
export function layers(act, u, head, night, here) {
  const addr = u.a.address;
  const sc = act.scene(addr);
  const s = act.file(addr);
  const out = [];
  const sfx = night ? "-n" : "";
  const k0 = hash(addr) % 400;

  if (s?.act === "pense" && u.a.status === "working") {
    out.push(div().absolute().left(16).top(head - 8).h(20).px(6).rounded(10).bg(P.parchHi).border(1).border_color(P.leatherHi)
      .flex().items_center().font_family(TITRE).font_weight(700).text_size(13).text_color(P.ink).whitespace_nowrap()
      .frames(["·", "· ·", "· · ·", "· · ·"], 420));
  }
  const drawn = Boolean(GESTES[u.h.id]?.[sc]);      // a hero with the gesture has its effects drawn in its frames
  if (here && sc === "champ") {
    // clods of earth and bits of straw thrown up by the hoe
    for (let k = 0; k < (drawn ? 0 : 4); k++) {
      const per = 900 + k * 170 + k0, side = k % 2 ? -1 : 1;
      out.push(div().id(`motte-${addr}-${k}`).absolute().w(k === 3 ? 2 : 4).h(k === 3 ? 5 : 3).bg(k === 3 ? "#e3c46a" : k === 1 ? "#5e3e22" : "#7a5430")
        .loop("left", { from: side * 6, to: side * (18 + k * 6), period: per, easing: "linear" })
        .loop("top", { from: -2, to: -18 - k * 4, period: per / 2, easing: "ease-out" })
        .loop("opacity", { from: 1, to: 0, period: per, easing: "linear" }));
    }
  }
  if (here && sc === "mine") {
    // sparks off the rock face, and grey chips
    for (let k = 0; k < (drawn ? 0 : 5); k++) {
      const per = 520 + k * 110 + k0 / 2, side = k % 2 ? -1 : 1, spark = k < 3;
      out.push(div().id(`etincelle-${addr}-${k}`).absolute().w(spark ? 3 : 4).h(spark ? 3 : 3).bg(spark ? (k === 1 ? "#ffd66b" : "#ff9a3c") : "#9a958c")
        .loop("left", { from: side * 8, to: side * (20 + k * 7), period: per, easing: "ease-out" })
        .loop("top", { from: head + 30, to: head + 10 - k * 5, period: per / 2, easing: "ease-out" })
        .loop("opacity", { from: 1, to: 0, period: per, easing: "linear" }));
    }
    if (night) out.push(div().absolute().left(-36).top(head + 6).w(72).h(60).rounded(36).bg("#ffb04a").opacity(0.16));
  }
  if (here && sc === "chasse" && u.h.item === "bow" && !drawn) {
    // arrows flying to the target, 76 px to the right
    const knife = false;
    const f = faceOf(u.h);
    for (let k = 0; k < 2; k++) {
      const per = 1250 + k * 160 + k0 / 3;
      out.push(div().id(`trait-${addr}-${k}`).absolute().top(head + 30 + k * 6).w(knife ? 7 : 14).h(2).bg(knife ? "#c9d3dc" : "#7a5430")
        .child(div().absolute().left(f > 0 ? (knife ? 5 : 11) : -1).top(-1).w(3).h(4).bg(knife ? "#e6eef5" : "#b8c4cc"))
        .loop("left", { from: f > 0 ? 12 : -26, to: f > 0 ? 62 : -76, period: per, easing: "linear" })
        .loop("opacity", { from: 1.6, to: -0.4, period: per, easing: "linear" }));
    }
  }
  // the second talent of a trade shows where the hero plies it (core/quete.js)
  const gifted = here && TRADES.includes(sc) && knows(act.src.sheet(u.h.id), sc, 1, act.prefs.preview());
  const beside = act.gesture(addr, u.h, sc)?.foot;  // the span of the rock, the heap or the basket its gesture draws
  const bx = beside ? Math.round((beside[0] + beside[1]) / 2) : 26;
  if (gifted && sc === "mine") {
    // gold in the rock: nuggets leap from it
    for (let k = 0; k < 3; k++) {
      const per = 1300 + k * 260 + k0, side = k === 1 ? 1 : -1;
      out.push(div().id(`pepite-${addr}-${k}`).absolute().w(5).h(4).rounded(1).bg(k === 2 ? "#fff0a8" : "#ffcf3a").border(1).border_color("#a8741a")
        .loop("left", { from: bx - 2, to: bx + side * (10 + k * 7), period: per, easing: "ease-out" })
        .loop("top", { from: -24, to: -44 - k * 6, period: per / 2, easing: "ease-out" })
        .loop("opacity", { from: 1.4, to: 0, period: per, easing: "linear" }));
    }
  }
  if (gifted && sc === "champ") {
    // flowers come up where it digs
    const cols = /** @type {const} */ (["#e0524a", "#f2c84a", "#ffffff", "#e88ab8", "#6aa8e8"]);
    for (let k = 0; k < 5; k++) {
      const x = [-30, -18, 14, bx + 16, bx + 28][k], per = 2600 + k * 420;
      out.push(div().id(`fleur-${addr}-${k}`).absolute().left(x).top(-11).w(8).h(13)
        .loop("opacity", { from: 0.2, to: 1.8, period: per })
        .child(div().absolute().left(3).top(5).w(2).h(8).bg("#3c7a2c"))
        .child(div().absolute().left(0).top(0).w(8).h(7).rounded(4).bg(cols[k]).border(1).border_color("#00000055"))
        .child(div().absolute().left(3).top(2).w(2).h(2).bg(k === 1 ? "#c8742a" : "#f6e27a")));
    }
  }
  if (gifted && sc === "chasse") {
    // a bull's-eye: gold flashes on the target
    const tx = u.h.item === "bow" ? 84 : 51, S = CREATURES._effets["enchant-3"], per = 1500 + k0;
    // a gold ring closes on the bull's-eye, then it flashes
    out.push(div().id(`cerne-${addr}`).absolute().left(tx - 9).top(-45).size(18).rounded(9).border(2).border_color("#ffcf3a")
      .loop("opacity", { from: 0.1, to: 1.3, period: per, easing: "ease-in" }));
    if (S) out.push(image(`${FX}/enchant-3.png`).id(`mille-${addr}`).absolute().left(tx - S.w / 2).top(-36 - S.h / 2).w(S.w).h(S.h)
      .loop("opacity", { from: -0.5, to: 1.5, period: per, easing: "ease-in" }));
  }
  if (gifted && sc === "palantir") {
    // the stone answers: a second, wider halo
    out.push(div().id(`vision-${addr}`).absolute().left(-2).top(-58).w(74).h(64).rounded(37).border(2).border_color("#d8c2ff")
      .loop("opacity", { from: 0, to: 0.7, period: 2300 }));
  }
  if (here && sc === "foret") {
    for (let k = 0; k < 2; k++) {
      const per = 5200 + k * 1700, cx0 = -40 + k * 30, cy0 = head - 34 - k * 14;
      const R = CREATURES.corbeau;
      if (!R) break;
      const f0 = R.vol0, f2 = R.vol2;
      out.push(div().id(`corbeau-${addr}-${k}`).absolute().left(cx0).top(cy0).w(0).h(0)
        .loop("left", { from: cx0 - 30, to: cx0 + 60, period: per })
        .loop("top", { from: cy0 - 8, to: cy0 + 8, period: per / 2.3 })
        .child(image(`${CRE}/corbeau/vol2${sfx}.png`).id(`cb2-${addr}-${k}`).absolute().left(-f2.w / 2).top(-f2.h / 2).w(f2.w).h(f2.h).loop("opacity", { from: 7, to: -6, period: 260 + k * 40, easing: "linear" }))
        .child(image(`${CRE}/corbeau/vol0${sfx}.png`).id(`cb0-${addr}-${k}`).absolute().left(-f0.w / 2).top(-f0.h / 2).w(f0.w).h(f0.h).loop("opacity", { from: -6, to: 7, period: 260 + k * 40, easing: "linear" })));
    }
  }
  if (here && sc === "palantir") {
    // the seeing-stone on its pedestal, at the hero's side: a dark globe with a violet fire inside
    out.push(div().absolute().left(22).top(-26).w(26).h(30)
      .child(div().absolute().left(6).top(16).w(14).h(14).bg("#4a4250").border(1).border_color("#1d1820"))
      .child(div().absolute().left(2).top(26).w(22).h(4).bg("#3a3340"))
      .child(div().id(`halo-pal-${addr}`).absolute().left(-10).top(-12).w(46).h(40).rounded(23).bg("#8a5cff")
        .loop("opacity", { from: 0.05, to: 0.35, period: 1800 }))
      .child(div().absolute().left(3).top(-2).w(20).h(20).rounded(10).bg("#1a0f24").border(1).border_color("#000000"))
      .child(div().id(`feu-pal-${addr}`).absolute().left(8).top(3).w(10).h(10).rounded(5).bg("#b48cff")
        .loop("opacity", { from: 0.3, to: 1, period: 1100 }))
      .child(div().absolute().left(7).top(1).w(3).h(3).bg("#ffffffaa")));
  }
  if (sc === "medite") {
    out.push(image(`${FX}/halo.png`).id(`halo-${addr}`).absolute().left(-33).top(-30).w(66).h(36).opacity(0.7)
      .loop("opacity", { from: 0.25, to: 0.8, period: 2400 }));
    for (let k = 0; k < 3; k++) {
      const per = 3600, y0 = -40;
      out.push(image(`${FX}/etincelle.png`).id(`rune-${addr}-${k}`).absolute().left(-30).top(y0).w(15).h(15)
        .loop("left", { from: -38 + k * 8, to: 30 - k * 8, period: per + k * 500 })
        .loop("top", { from: y0 - 18 + k * 6, to: y0 + 8 - k * 4, period: (per + k * 500) / 2 })
        .loop("opacity", { from: 0.3, to: 1, period: 900 + k * 200 }));
    }
    out.push(div().id(`cristal-${addr}`).absolute().left(-4).top(head - 14).w(8).h(12).rounded(2).bg("#c9a7ff").border(1).border_color("#5b2ca8")
      .loop("top", { from: head - 12, to: head - 18, period: 1800 }).loop("opacity", { from: 0.55, to: 1, period: 1200 }));
  }
  // will-o'-the-wisps: one per running subagent
  const subs = Math.min(4, s?.subs ?? 0);
  for (let k = 0; k < subs; k++) {
    const per = 4200 + k * 900, far = (k % 2 ? -1 : 1) * (70 + k * 30), y0 = head + 10 - k * 9;
    out.push(div().id(`feu-follet-${addr}-${k}`).absolute().left(0).top(y0).size(14).rounded(7).bg("#9ff3ff33")
      .loop("left", { from: -7, to: far, period: per })
      .loop("top", { from: y0, to: y0 - 22, period: per / 3 })
      .child(div().id(`ff-coeur-${addr}-${k}`).absolute().left(4).top(4).size(6).rounded(3).bg("#e6fdff").loop("opacity", { from: 0.6, to: 1, period: 500 + k * 90 })));
  }
  const says = [];
  if (act.recent(s?.commitT, 4000)) {
    out.push(image(`${FX}/sceau.png`).id(`sceau-${addr}`).absolute().left(-12).top(head - 30).w(24).h(24)
      .loop("top", { from: head - 24, to: head - 34, period: 1400 }));
    says.push([tr("sealed"), "#f6e3a8", P.ink]);
  }
  // git push: a great eagle carries the message away east
  if (act.recent(s?.pushT, 7000)) {
    out.push(div().id(`aigle-${addr}`).absolute().left(0).top(head - 10).w(0).h(0)
      .loop("left", { from: 0, to: 1100, period: 7000, easing: "ease-in" })
      .loop("top", { from: head - 10, to: head - 170, period: 7000, easing: "linear" })
      .child(image(`${FX}/aigle-0${sfx}.png`).id(`ai0-${addr}`).absolute().left(-25).top(-13).w(50).h(26).loop("opacity", { from: 7, to: -6, period: 420, easing: "linear" }))
      .child(image(`${FX}/aigle-1${sfx}.png`).id(`ai1-${addr}`).absolute().left(-25).top(-13).w(50).h(26).loop("opacity", { from: -6, to: 7, period: 420, easing: "linear" })));
    if (Date.now() - s.pushT < 3500) says.push([tr("sent"), P.parchHi, P.ink]);
  }
  if (act.recent(s?.essai?.t, RESULT)) says.push(s.essai.ok ? [tr("testsOk"), "#d9f2c4", "#2f5a1c"] : [tr("testsKo"), P.parchHi, P.red]);
  says.forEach(([text, bg, fg], i) => out.push(bubble(text, bg, fg, head - 8 - i * 24)));
  if (s?.errT && (s.err ?? 0) > 0 && Date.now() - s.errT < 1500) {
    out.push(div().id(`coup-recu-${addr}`).absolute().left(-26).top(-14).w(52).h(28).rounded(14).bg("#ff3b3044").loop("opacity", { from: 0.2, to: 1, period: 180 }));
    out.push(div().absolute().left(-36).top(head - 8).h(20).px(5).rounded(3).bg(P.parchHi).border(1).border_color(P.red)
      .flex().items_center().font_family(TITRE).font_weight(700).text_size(12).text_color(P.red).whitespace_nowrap().child(tr("ouch")));
  }
  return out;
}

function bubble(text, bg, fg, top) {
  return div().absolute().left(16).top(top).h(20).px(6).rounded(3).bg(bg).border(1).border_color(P.leatherHi)
    .flex().items_center().font_family(TITRE).font_weight(700).text_size(12).text_color(fg).whitespace_nowrap().child(text);
}

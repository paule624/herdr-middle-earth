// The foe or the training dummy beside a hero at its fight or its test (core/activite.js counts the
// blows): it answers the hero's drawn gesture frame for frame (it attacks, is parried, is hit), shows
// the blows it has left and its name, and falls in a cloud of dust once felled.

import { div, image } from "gpui-kit";
import { TITRE, ART } from "../kit.js";
import { hash } from "../core/hash.js";
import { CREATURES } from "../data/bestiaire-data.js";
import { FALL, RESULT, beganAt, boss, foe, gestOf, strikes } from "../core/activite.js";
import { faceOf } from "../core/metiers.js";
import { t as tr } from "../i18n.js";

const CRE = `${ART}/bestiaire`;
// how a foe answers each frame of a hero's gesture (tools/gestes.py): P stands ready, A attacks,
// T is hit; the blows land on the frames the gesture draws them, the parry meets the attack
const REPLY = {
  tranche: "PPPPPPPPPTTTTPPPPPPP", salve: "PPPPPPPPTTPTTPTTPPPP", fracas: "PPPPPPPPTTTTPPPPPPPP", foudre: "PPPPPPPTTTTTPPPPPPPP",
  etoiles: "PPPPPPPPPPTTTTTPPPPP", moisson: "PPPPPPPPPPPPPPPPPPPP", anneau: "PPPPPPPPPAAAAPPPPPPP",
  epee: "PPPPPTTTPAAAAPPPPTTTPPPP", hache: "APPPPPTTTPPA", pelle: "APPPPPTTTPPA", tir: "PPPPPPPPPPPTTTPPPAAAAPPP",
  baton: "PPPPPPAAAAPPPPPPPPPPPPPPPTTTPPPP", lumiere: "PPPPPPAAAAPPPPPPPPPPPPPPPTTTPPPP",
};
// a master stroke plays once: its last frame is held until the map takes the gesture back
const held = (seq, u) => (beganAt(u) === null ? seq : [...seq, ...Array(10).fill(seq[seq.length - 1])]);

/** The foe or the dummy beside a hero, as its own depth-sorted element: { z, el } or null. */
export function creature(act, u, night, here, t, vue) {
  const addr = u.a.address;
  if (!here || act.off) return null;
  const s = act.file(addr);
  if (!s) return null;
  const sc = act.scene(addr);
  const dummy = sc === "test" || sc === "chasse" || (act.recent(s.essai?.t, RESULT) && sc !== "combat");
  if (sc !== "combat" && !dummy) return null;
  const side = faceOf(u.h);
  const big = !dummy && boss(s);
  const drawn = Boolean(gestOf(u, sc));
  // an archer shoots from afar (always, once its shot is drawn frame by frame: its arrow flies 84 px)
  const reach = u.h.item === "bow" && (drawn || sc === "chasse") ? 84 : sc === "chasse" ? 46 : big ? 84 : 52;
  const x = Math.round(u.x + side * reach), y = Math.round(u.y + (sc === "chasse" ? 2 : 10));
  const kids = dummy ? dummyOf(act, u, s, night ? "-n" : "", side, vue, sc) : fight(act, u, s, night ? "-n" : "", side, t, vue);
  // under a gesture's frames, so that the blade, the arrow and the sparks show over what they strike
  return { z: drawn ? u.y - 1 : y + 3, el: div().absolute().left(x).top(y).w(0).h(0).children(kids) };
}

function dummyOf(act, u, s, sfx, side, vue, sc) {
  const D = CREATURES.mannequin;
  if (!D) return [];
  const g = side > 0 ? "" : "-g";
  const at = (pose) => { const p = D[pose]; return image(`${CRE}/mannequin/${pose}${g}${sfx}.png`).absolute().left(-p.ax).top(-p.ay + 4).w(p.w).h(p.h); };
  if (act.recent(s.essai?.t, RESULT)) return [at(s.essai.ok ? "abattu" : "pret")];
  // a hero whose blows are drawn frame by frame: the dummy takes them on the frames they land
  const gest = gestOf(u, sc), reply = gest && REPLY[gest.name];
  if (reply) {
    const view = vue(`cible-${u.a.address}`, `mannequin:${sfx}`, {
      frames: ["pret", "touche"].map((pose) => ({ src: `${CRE}/mannequin/${pose}${g}${sfx}.png`, x: -D[pose].ax, y: -D[pose].ay + 4, w: D[pose].w, h: D[pose].h })),
      seq: held([...reply].map((c) => (c === "T" ? 1 : 0)), u), fps: gest.fps * (beganAt(u) === null ? u.pose?.pace ?? 1 : 1), w: 0, h: 0,
      phase: beganAt(u) === null ? u.h.seed % 997 : -beganAt(u) },
    `${gest.name}:${beganAt(u) ?? ""}:${u.pose?.pace ?? 1}`);
    return [view ? div().absolute().left(0).top(0).w(0).h(0).child(view) : at("pret")];
  }
  const per = 900 + (hash(u.a.address) % 300);
  return [at("pret").id(`mq0-${u.a.address}`).loop("opacity", { from: 7, to: -6, period: per, easing: "linear" }),
    at("touche").id(`mq1-${u.a.address}`).loop("opacity", { from: -6, to: 7, period: per, easing: "linear" })];
}

function fight(act, u, s, sfx, side, t, vue) {
  const addr = u.a.address;
  const h = act.hits.get(addr) ?? { coups: s.coups ?? 0, at: 0, hit: 0, felled: [] };
  const B = act.blowsFor(s, u.h);
  const sp = boss(s) ? "troll" : foe(addr, s.tache ?? 0, Math.floor(strikes(s) / B), u.h.region);
  const now = Date.now();
  const hit = now - h.hit < 900;
  const out = [];
  let top = 60;
  {
    const D = CREATURES[sp];
    if (!D) return [];
    const g = side > 0 ? "" : "-g";
    top = D.pret.h;
    const sprite = (pose) => { const p = D[pose]; return image(`${CRE}/${sp}/${pose}${g}${sfx}.png`).absolute().left(-p.ax).top(-p.ay + 4).w(p.w).h(p.h); };
    // the foe answers the hero's drawn gesture frame for frame: it attacks, is parried, is hit
    // (asked for even during a real blow, so the view is kept)
    const gest = gestOf(u, "combat"), reply = gest && REPLY[gest.name];
    const view = reply ? vue(`foe-${addr}`, `${sp}:${sfx}`, {
      frames: ["pret", "attaque", "touche"].map((pose) => ({ src: `${CRE}/${sp}/${pose}${g}${sfx}.png`, x: -D[pose].ax, y: -D[pose].ay + 4, w: D[pose].w, h: D[pose].h })),
      seq: held([...reply].map((c) => "PAT".indexOf(c)), u), fps: gest.fps * (beganAt(u) === null ? u.pose?.pace ?? 1 : 1), w: 0, h: 0,
      phase: beganAt(u) === null ? u.h.seed % 997 : -beganAt(u) },
    `${gest.name}:${beganAt(u) ?? ""}:${u.pose?.pace ?? 1}`) : null;
    if (hit) {
      out.push(sprite("touche"));
      out.push(div().id(`impact-${addr}`).absolute().left(-6).top(-D.pret.h / 2 - 4).size(12).rounded(6).bg("#fff6d8").loop("opacity", { from: 1, to: 0, period: 450 }));
    } else if (reply) {
      out.push(view ? div().absolute().left(0).top(0).w(0).h(0).child(view) : sprite("pret"));
    } else {
      const per = 1700 + (hash(addr) % 400);
      out.push(sprite("pret").id(`cr0-${addr}`).loop("opacity", { from: 7, to: -6, period: per, easing: "linear" }));
      out.push(sprite("attaque").id(`cr1-${addr}`).loop("opacity", { from: -6, to: 7, period: per, easing: "linear" }));
    }
  }
  // blows left: pips over the foe, and its name
  const left = B - (strikes(s) % B);
  out.push(div().absolute().left(-2.5 * B).top(-top - 8).flex().gap(1)
    .children(Array.from({ length: B }, (_, i) => div().w(4).h(3).bg(i < left ? "#e5685a" : "#3a2a2a").border(1).border_color("#000000"))));
  out.push(div().absolute().left(-40).top(-top - 24).w(80).flex().justify_center()
    .child(div().px(4).rounded(2).bg("#3a0f0ccc").font_family(TITRE).font_weight(700).text_size(10).text_color("#f2b8a8").child(tr("foes")[sp] ?? sp)));
  for (const f of h.felled) {
    {
      const F = CREATURES[f.species];
      if (!F) continue;
      const p = F.touche;
      out.push(image(`${CRE}/${f.species}/touche${side > 0 ? "" : "-g"}${sfx}.png`).id(`chute-${addr}-${f.at}`).absolute().left(side * 14 - p.ax).top(-p.ay).w(p.w).h(p.h)
        .loop("opacity", { from: 0.9, to: 0, period: FALL }).loop("top", { from: -p.ay, to: -p.ay - 16, period: FALL }));
    }
    out.push(div().id(`poussiere-${addr}-${f.at}`).absolute().left(side * 14 - 14).top(-22).size(28).rounded(14).bg("#e8e2d0aa")
      .loop("opacity", { from: 0.8, to: 0, period: FALL }));
  }
  return out;
}

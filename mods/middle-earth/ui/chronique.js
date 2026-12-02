// The chronicle, bottom left of the map (ui/carte.js): what happened, told as the Fellowship's
// chronicle tells it: a hero joins, sets out, is done, calls for aid, fells a foe, seals a commit,
// sends an eagle, rises in level or learns a talent, and the Black Rider that comes for a hero
// blocked too long. Its lines are kept between sessions by the source (core/ports.js).

import { div } from "gpui-kit";
import { h_flex } from "gpui-base";
import { P, TITRE } from "./kit.js";
import { t as tr } from "./i18n.js";

/** A hero blocked this long draws a Black Rider (ms). */
export const NAZGUL_AFTER = 120_000;

export class Chronique {
  /** @param {import("../core/ports.js").Source} src */
  constructor(src) {
    this.src = src;
    this.log = src.journal.load();
    this.prev = null;                 // address -> status
    /** @type {Map<string, string>} the companions on the map, by address: their names */
    this.aides = new Map();
    this.seen = new Map();            // address -> { felled, commitT, pushT } already told
    this.blockedSince = new Map();
  }

  /** Adds a line to the chronicle (newest first, 40 kept, saved between sessions). */
  tell(text, kind) {
    this.log.unshift({ at: Date.now(), text, kind });
    this.log = this.log.slice(0, 40);
    this.src.journal.save(this.log);
  }

  /** What happened since the last render, told as the chronicle tells it. */
  update(units, act) {
    const now = Date.now();
    const cur = new Map(units.map((u) => [u.a.address, u.a.status]));
    const nameOf = (addr) => units.find((x) => x.a.address === addr)?.h.name ?? "";
    if (this.prev) {
      for (const u of units) {
        const was = this.prev.get(u.a.address), st = u.a.status, n = u.h.name;
        if (was === undefined && u.a.helps) { this.tell(tr("chron").aids(n, nameOf(u.a.helps)), "working"); continue; }   // core/aides.js
        if (was === undefined) { this.tell(tr("chron").joins(n), "idle"); continue; }
        if (was === st) continue;
        if (st === "working") this.tell(tr("chron").sets(n, u.a.tab_name), "working");
        else if (st === "done") this.tell(tr("chron").done(n), "done");
        else if (st === "blocked") this.tell(tr("chron").help(n), "blocked");
      }
      for (const [addr] of this.prev) {
        if (cur.has(addr)) continue;
        const aide = this.aides.get(addr);
        this.tell(aide ? tr("chron").back(aide) : tr("chron").leaves(), "idle");
      }
    }
    this.prev = cur;
    this.aides = new Map(units.filter((u) => u.a.helps).map((u) => [u.a.address, u.h.name]));   // to name the one who goes
    for (const g of act.quete.news.splice(0)) {            // the talents just gained
      const u = units.find((x) => x.a.address === g.addr);
      if (u) this.tell(tr("chron").talent(u.h.name, tr("nodes")[g.branch][g.node], tr("branches")[g.branch]), "done");
    }
    for (const u of units) {
      const addr = u.a.address, s = act.file(addr), h = act.hits.get(addr);
      const k = this.seen.get(addr) ?? { felled: 0, commitT: s?.commitT ?? 0, pushT: s?.pushT ?? 0 };
      for (const f of h?.felled ?? []) if (f.at > k.felled) { k.felled = f.at; this.tell(tr("chron").felled(u.h.name, tr("foeA")[f.species] ?? f.species), f.species === "troll" ? "blocked" : "working"); }
      if (s?.commitT && s.commitT > k.commitT && now - s.commitT < 60_000) { k.commitT = s.commitT; this.tell(tr("chron").sealed(u.h.name), "done"); }
      if (s?.pushT && s.pushT > k.pushT && now - s.pushT < 60_000) { k.pushT = s.pushT; this.tell(tr("chron").eagle(u.h.name), "done"); }
      const up = act.quete.up(addr);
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

  /** The chronicle, bottom left of the map: the last lines, fading with age. */
  view() {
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
}

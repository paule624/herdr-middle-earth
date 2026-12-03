// The command panel, under the realms: the Animations switch and the chosen hero (the focused
// agent): its card, its level and deeds in the quest (core/quete.js), Go and Next, and the choice of
// which member of the Fellowship it is.

import { div, image } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { host } from "../adapters/herdr.js";
import { P, ART, TITRE, DECO, txt, title, fleuron, portrait, gem, TONE, zoom, heroKind } from "./kit.js";
import { t, lang } from "./i18n.js";
import { CAST_SIZE, heroAt } from "../core/heros.js";
import { GAIN, knows, niveau, talent, NODES, SKILL_EVERY, SKILL_LEVEL } from "../core/quete.js";
import { aptitude, tradesOf } from "../core/metiers.js";
import { CREATURES } from "../data/bestiaire-data.js";

export default class Commande {
  constructor(src) { /** @type {import("../core/ports.js").Source} */ this.src = src; }

  init() { this.w = 268; this.pick = false; }

  render() {
    const pos = /** @type {Record<string, [number, number, string]>} */ (host.shared("tdm.pos") ?? {});
    const src = this.src, demo = src.demo;
    const units = src.agents().filter((a) => pos[a.address]).map((a) => ({
      a, h: src.hero(a.address, a.program, a.app), pos: { x: pos[a.address][0], y: pos[a.address][1] }, doing: pos[a.address][2],
    }));
    const fa = src.agents().find((a) => a.focused);
    const sel = units.find((u) => u.a.focused) ?? (fa ? { a: fa, h: src.hero(fa.address, fa.program, fa.app), doing: fa.status } : null);
    const tight = this.w < 260;       // a column dragged narrower than the layout's own: smaller labels
    const btn = (id, label, fn) => h_flex().id(id).flex_1().h(28).items_center().justify_center().cursor_pointer().rounded(3)
      .bg(P.leatherHi).border(1).border_color(P.goldLo).hover((s) => s.border_color(P.goldHi).bg("#3e2c1f"))
      .active((s) => s.bg(P.leatherLo))
      .on_click(fn)
      .child(div().font_family(TITRE).font_weight(700).text_size(tight ? 11 : 13).text_color(P.cream).child(label));

    // the choice of the character: every member of the Fellowship with its level; one already
    // played by another agent changes places with this one
    const picker = (a, h) => {
      const all = src.agents().map((x) => src.hero(x.address, x.program, x.app).id);
      const cell = (i) => {
        const c = heroAt(i, { lang: lang() }), lv = niveau(src.sheet(c.id).xp), mine = c.id === h.id;
        return v_flex().id(`choix-${i}`).w(34).items_center().py(2).rounded(3).cursor_pointer()
          .border(1).border_color(mine ? P.gold : "#00000000").bg(mine ? "#e2cc9a" : "#00000000")
          .hover((s) => s.bg("#e2cc9a"))
          .tooltip(`${c.name} ${c.epithet} · ${t("ranks")[lv.rang]}, ${t("lvl")} ${lv.n}${!mine && all.includes(c.id) ? ` · ${t("swap")}` : ""}`)
          .on_click((_e, cx) => { src.choose(a.address, i); this.pick = false; cx.notify(); })
          .child(portrait(c, 30))
          .child(txt(String(lv.n), 10, mine ? P.ink : P.inkFaint, 800));
      };
      return v_flex().gap(6)
        .child(h_flex().flex_wrap().gap(1).justify_center().children(Array.from({ length: CAST_SIZE }, (_, i) => cell(i))))
        .child(h_flex().child(btn("annuler", t("cancel"), (_e, cx) => { this.pick = false; cx.notify(); })));
    };

    // the hero's talents (core/quete.js): a path per branch of its work, its three talents along it as
    // medallions the mastery reaches one after the other
    const talents = (h) => {
      const all = host.preview(), sheet = src.sheet(h.id);
      const row = (b, i) => {
        const m = talent(sheet, b), apt = b === "combat" ? 1 : aptitude(h, b);
        const at = m.n + m.into / m.need;                       // where the mastery stands, 1 to 10 and beyond
        const got = (k) => knows(sheet, b, k, host.preview());
        const stage = (k) => {                                  // the stretch of path that leads to talent k
          const from = k ? NODES[k - 1] : 1, fill = all ? 1 : Math.max(0, Math.min(1, (at - from) / (NODES[k] - from)));
          return div().flex_1().min_w(0).h(4).bg("#cdb98a").child(div().h(4).w(`${Math.round(100 * fill)}%`).bg(P.gold));
        };
        const node = (k) => {
          const on = got(k), next = !on && (k === 0 || got(k - 1));
          return div().id(`talent-${b}-${k}`).flex_none().size(16).rounded(8).border(2).border_color(on ? P.goldLo : next ? P.gold : "#cdb98a")
            .bg(on ? P.gold : P.parchHi).flex().items_center().justify_center()
            .tooltip(`${t("nodes")[b][k]} : ${t("nodeTip")[k === 0 ? "quick" : k === 2 ? "master" : b]} (${t("mastery")} ${NODES[k]})`)
            .child(div().size(4).rounded(2).bg(on ? P.leather : "#00000000"));
        };
        const name = (k) => h_flex().flex_1().min_w(0).justify_end()
          .child(txt(t("nodes")[b][k], 10, got(k) ? P.ink : P.inkFaint, got(k) ? 800 : 700).truncate());
        return v_flex().id(`branche-${b}`).gap(3).pt(i ? 7 : 0).when(i > 0, (el) => el.border_t(1).border_color(P.parchEdge))
          .child(h_flex().gap(6).items_center()
            .child(div().font_family(TITRE).font_weight(700).text_size(13).text_color(P.ink).child(t("branches")[b]))
            .when(apt !== 1, (el) => el.child(txt(apt > 1 ? t("gifted") : t("clumsy"), 10, apt > 1 ? "#4f7a2a" : P.inkFaint, 800).flex_none()))
            .child(div().flex_1())
            .child(txt(`${t("mastery")} ${m.n}`, 11, P.inkSoft, 800).flex_none()))
          .child(h_flex().items_center().children([0, 1, 2].flatMap((k) => [stage(k), node(k)])))
          .child(h_flex().children([0, 1, 2].map(name)));
      };
      return v_flex().id("talents").gap(7).tooltip(t("talentsTip"))
        .child(h_flex().gap(8).items_center()
          .child(portrait(h, 30))
          .child(div().flex_1().min_w(0).font_family(DECO).font_weight(700).text_size(15).text_color(P.ink).child(h.name))
          .child(div().w(92).flex_none().flex().child(btn("retour", `«  ${t("back")}`, (_e, cx) => { this.tree = false; host.setPreview(false); cx.notify(); }))))
        .child(v_flex().gap(7).px(9).py(8).rounded(2).bg(P.parchHi).border(1).border_color(P.parchEdge)
          .children(["combat", ...tradesOf(h)].map(row)))
        .child(txt(t("talentsHint"), 11, P.inkFaint, 700));
    };

    const card = !sel ? v_flex().flex_1().items_center().justify_center().child(txt(t("noneChosen"), 13, P.inkFaint, 700)) : (() => {
      const { a, h } = sel;
      const st = a.status;
      if (this.pick && !demo) return picker(a, h);
      if (this.tree || host.preview()) return talents(h);
      // the quest (core/quete.js): level, rank, experience towards the next level, deeds
      const f = src.sheet(h.id), lv = niveau(f.xp);
      const badge = CREATURES._effets[`rang-${lv.rang}`];
      const deedTip = (k) => t("deedTip")[k](GAIN);
      const deed = (k) => h_flex().id(`fait-${k}`).w_full().justify_between().gap(6).tooltip(deedTip(k))
        .child(txt(t("deeds")[k], 12, P.inkSoft, 700).truncate())
        .child(txt(String(f[k]), 12, P.ink, 800).flex_none());
      const quest = v_flex().id("fiche").gap(5).px(8).py(6).rounded(2).bg(P.parchHi).border(1).border_color(P.parchEdge).tooltip(["coups", "taches", "abattus", "essais", "commits", "pushs"].map(deedTip).join("\n"))
        // (the level and the rank in full, even in a narrow panel; what a rank brings is in the tooltip)
        .child(h_flex().id("rang").gap(5).items_center().tooltip(t("ranksTip"))
          .when(Boolean(badge), (el) => el.child(image(`${ART}/effets/rang-${lv.rang}.png`).flex_none().w(Math.round(badge.w * 2 / 3)).h(Math.round(badge.h * 2 / 3))))
          .child(div().flex_none().font_family(TITRE).font_weight(700).text_size(13).text_color(P.ink).child(`${t("level")} ${lv.n}`))
          .child(txt(`· ${t("ranks")[lv.rang]}`, 12, P.inkSoft, 800).flex_none()))
        .child(h_flex().gap(6).items_center()
          .child(div().relative().flex_1().min_w(0).h(9).rounded(2).bg(P.leather).border(1).border_color(P.goldLo).overflow_hidden()
            .child(div().absolute().left(0).top(0).bottom(0).w(`${Math.round((100 * lv.into) / lv.need)}%`).bg(P.gold)))
          .child(txt(`${lv.into} / ${lv.need}`, 11, P.inkFaint, 700).flex_none()))
        .child(h_flex().id("coup-de-maitre").gap(5).items_center().tooltip(t("skillTip", SKILL_EVERY[lv.rang]))
          .child(txt(`${t("skill")} :`, 12, P.inkSoft, 700).flex_none())
          .child(lv.n >= SKILL_LEVEL ? txt(t("skills")[h.item] ?? "", 12, P.ink, 800).truncate()
            : txt(`${t("skills")[h.item] ?? ""}, ${t("skillAt", SKILL_LEVEL)}`, 12, P.inkFaint, 700).truncate()))
        .child(h_flex().gap(12).items_start()
          .child(v_flex().flex_1().min_w(0).gap(1).children(["coups", "taches", "abattus"].map(deed)))
          .child(v_flex().flex_1().min_w(0).gap(1).children(["essais", "commits", "pushs"].map(deed))));
      // the hero's trade for commands and thinking: it changes with each task, or is kept (core/metiers.js);
      // a + or a - marks what its people are made for, or not
      const kept = host.pinned(h.id);
      const chip = (key, label, on, tip) => h_flex().id(`metier-${key}`).flex_1().min_w(0).h(22).items_center().justify_center().cursor_pointer().rounded(2)
        .border(1).border_color(on ? P.goldHi : P.parchEdge).bg(on ? P.leather : P.parchHi).tooltip(tip)
        .hover((s) => s.border_color(P.goldHi))
        .on_click(() => host.pin(h.id, key === "auto" ? null : key))
        .child(txt(label, tight ? 10 : 11, on ? P.cream : P.inkSoft, 800).truncate());
      const trades = tradesOf(h);
      const metiers = h_flex().id("metiers").gap(4)
        .child(chip("auto", t("auto"), !kept || !trades.includes(kept), t("autoTip")))
        .children(trades.map((tr) => {
          const apt = aptitude(h, tr);
          return chip(tr, `${t("trades")[tr]}${apt > 1 ? " +" : apt < 1 ? " −" : ""}`, kept === tr,
            `${t("keepTip", t("trades")[tr])}${apt > 1 ? ` ${t("aptUp")}` : apt < 1 ? ` ${t("aptDown")}` : ""}`);
        }));
      return v_flex().gap(8)
        .child(h_flex().gap(10).items_start()
          .child(div().id("portrait").flex_none().p(4).rounded(3).bg(P.leather).border(2).border_color(P.goldLo)
            .when(!demo, (el) => el.cursor_pointer().hover((s) => s.border_color(P.goldHi)).tooltip(t("change"))
              .on_click((_e, cx) => { this.pick = true; cx.notify(); }))
            .child(portrait(h, 66)))
          .child(v_flex().flex_1().min_w(0).gap(2)
            .child(div().font_family(DECO).font_weight(700).text_size(18).text_color(P.ink).child(h.name))
            .child(txt(h.epithet, 13, P.inkSoft, 800))
            .child(txt(heroKind(h), 12, P.inkFaint, 700).truncate())
            .when(Boolean(h.prog), (el) => el.child(txt(h.prog, 12, P.inkFaint, 700).truncate()))   // (on its own line: a narrow panel cut it short)
            .child(h_flex().gap(5).items_center().pt(1)
              .child(gem(st, `sel-${a.address}`, 9))
              .child(txt(t("status")[st] ?? "", 13, st === "idle" ? P.inkSoft : (TONE[st] ?? P.inkSoft), 800)))))
        .child(quest)
        .when(Boolean(t("doing")[sel.doing]), (el) => el.child(h_flex().gap(6).items_center().px(8).py(4).rounded(2).bg(P.leather).border(1).border_color(P.goldLo)
          .child(div().font_family(TITRE).font_weight(700).text_size(12).text_color(P.gold).child(`${t("activity")} :`))
          .child(txt(t("doing")[sel.doing], 13, P.cream, 800).truncate())))
        .when(trades.length > 1, (el) => el.child(metiers))
        .child(div().px(8).py(4).rounded(2).bg("#e2cc9a").border(1).border_color(P.parchEdge)
          .child(txt(`${t("questLabel")} : ${/^\d+$/.test(a.tab_name ?? "") ? (String(a.title ?? "").replace(/^[^\p{L}\p{N}]+/u, "").trim() || a.tab_name) : (a.tab_name || "…")}`, 12, P.ink, 700).truncate()))
        .child(h_flex().gap(6)
          .when(!demo, (el) => el.child(btn("changer", t("hero"), (_e, cx) => { this.pick = true; cx.notify(); }).tooltip(t("change"))))
          .child(btn("arbre", t("talents"), (_e, cx) => { this.tree = true; cx.notify(); }))
          .child(btn("suivant", tight ? t("next") : `${t("next")}  »`, () => src.act("agent.next", {}))));
    })();

    return v_flex().id("commande").size_full().relative().overflow_hidden().bg(P.parch)
      .on_size_change((size, cx) => {
        const z = zoom();
        const w = Math.round(size.width / z);
        if (w !== this.w) { this.w = w; cx.notify(); }
      })
      .child(div().absolute().left(0).top(0).right(0).bottom(0).border(3).border_color(P.leatherHi))
      .child(div().absolute().left(5).top(5).right(5).bottom(5).border(1).border_color(P.goldLo))
      // inside the frame's two lines, so that what scrolls never passes over them
      .child(div().absolute().left(7).top(7).right(7).bottom(7).overflow_hidden().child(v_flex().id("commande-contenu").size_full().px(7).py(5).gap(6).overflow_y_scroll()
        .child(v_flex().items_center().gap(2)
          .child(title(this.pick && sel && !demo ? t("pick") : (this.tree || host.preview()) && sel ? t("talents") : t("chosen"), 15, P.ink))
          .child(fleuron(P.goldLo, 100)))
        .child(card)));
  }
}


// The left column: the Company's ledger on parchment. Each realm (space) is a card with its
// banner; under it, its quests (tabs) with the heroes on each. Click a realm or a quest to
// go there. At the foot: a new quest, a new realm.

import { div } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { P, txt, title, banner, fleuron, gem, portrait, button, clip } from "./kit.js";
import { t } from "./i18n.js";

export default class Registre {
  constructor(src) { /** @type {import("../core/ports.js").Source} */ this.src = src; }

  init() {}

  render() {
    const all = this.src.agents();
    const list = this.src.spaces();

    const quest = (sp, tab) => {
      const here = all.filter((a) => a.tab === tab.id);
      const on = sp.active && tab.active;
      return h_flex().id(`q-${tab.id}`).relative().gap(7).items_center().h(28).pl(12).pr(6).rounded(2).cursor_pointer()
        .when(on, (el) => el.bg("#d4b98299"))
        .hover((s) => s.bg("#e2cc9a"))
        .on_click(() => { if (!sp.active) this.src.act("space.select", { id: sp.id }); this.src.act("tab.select", { id: tab.id }); })
        .when(on, (el) => el.child(div().absolute().left(0).top(4).bottom(4).w(3).rounded(2).bg(P.red)))
        .child(gem(tab.status ?? "none", `q-${tab.id}`, 8))
        .child(txt(clip(questName(tab, here), 30), 13, on ? P.ink : P.inkSoft, on ? 800 : 700).flex_1().min_w(0).truncate())
        .child(h_flex().flex_none().gap(2).children(here.slice(0, 4).map((a) => portrait(this.src.hero(a.address, a.program, a.app), 20))));
    };

    const realm = (sp) => {
      const heroes = all.filter((a) => a.space === sp.id).length;
      const tabs = sp.tabs.filter((x) => !x.settled || x.active);
      return v_flex().id(`r-${sp.id}`).flex_none().gap(3).p(8).rounded(3)
        .bg(sp.active ? P.parchHi : "#efe2c2")
        .border(1).border_color(sp.active ? P.goldLo : "#c9ab76")
        .child(h_flex().id(`rh-${sp.id}`).gap(9).items_center().cursor_pointer()
          .on_click(() => this.src.act("space.select", { id: sp.id }))
          .child(banner(sp.name || sp.id, 40))
          .child(v_flex().flex_1().min_w(0).gap(1)
            .child(h_flex().gap(6).items_center()
              .child(title(`${roman(sp.index)} · ${clip(sp.name, 18)}`, 15, P.ink).truncate())
              .when(Boolean(sp.status), (el) => el.child(gem(sp.status, `r-${sp.id}`, 9))))
            .child(txt(t("realmLine", sp.tabs.length, heroes), 12, P.inkFaint, 700))))
        .child(v_flex().gap(1).pt(3).children(tabs.map((tab) => quest(sp, tab))));
    };

    return v_flex().size_full().relative().overflow_hidden().bg(P.parch)
      .child(div().absolute().left(0).top(0).right(0).bottom(0).border(3).border_color(P.leatherHi))
      .child(div().absolute().left(5).top(5).right(5).bottom(5).border(1).border_color(P.goldLo))
      .child(v_flex().size_full().p(12).gap(10)
        .child(v_flex().flex_none().items_center().gap(2).pt(2)
          .child(title(t("realms"), 18, P.ink))
          .child(fleuron(P.goldLo, 110)))
        .child(v_flex().id("contrees").flex_1().min_h(0).gap(8).overflow_y_scrollbar().children(list.map(realm)))
        .child(h_flex().flex_none().gap(8).justify_center().pt(2)
          .child(button("nouvelle-quete", `+ ${t("newQuest")}`, () => this.src.act("tab.new", {}), { tip: t("newQuestTip") }))
          .child(button("nouvelle-contree", `+ ${t("newRealm")}`, () => this.src.act("space.new", {}), { tip: t("newRealmTip") }))));
  }
}

/** A quest's name: the tab's, else what its first hero is working on (the terminal title). */
function questName(tab, here) {
  if (tab.named) return tab.name;
  const title = String(here[0]?.title ?? "").replace(/^[^\p{L}\p{N}]+/u, "").trim();
  return title || tab.name;
}

function roman(n) {
  /** @type {Array<[number, string]>} */
  const R = [[10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"]];
  let s = "", x = Math.max(1, n | 0);
  for (const [v, r] of R) while (x >= v) { s += r; x -= v; }
  return s;
}


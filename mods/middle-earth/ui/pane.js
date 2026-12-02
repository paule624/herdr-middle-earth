// A pane's header: a leather strip with a gold rule. The hero working in it (medallion, name,
// class, program), its status, the folder and branch, and the pane's buttons.

import { div } from "gpui-kit";
import { h_flex } from "gpui-base";
import { host } from "../adapters/herdr.js";
import { P, TITRE, txt, portrait, heroLine, folder, TONE } from "./kit.js";
import { t } from "./i18n.js";

export default class PaneHead {
  constructor(src) { /** @type {import("../core/ports.js").Source} */ this.src = src; }

  init() {}

  render() {
    const me = host.props()?.pane;
    const p = host.panes().find((x) => x.pane === me);
    const base = div().size_full().relative().overflow_hidden().bg(P.leather)
      .child(div().absolute().left(0).right(0).bottom(0).h(1).bg(P.goldLo));
    if (!p) return base;
    const hero = p.terminal && p.status ? this.src.hero(p.terminal, p.program, null) : null;
    const st = p.status;
    const btn = (glyph, tip, cmd, args, danger) => div().id(`${glyph}-${me}`).flex_none().w(22).h(20).rounded(2)
      .flex().items_center().justify_center().cursor_pointer()
      .bg(P.leatherHi).border(1).border_color(P.goldLo)
      .hover((s) => s.border_color(danger ? P.blocked : P.goldHi).bg("#3e2c1f"))
      .on_mouse_down("left", (_e, cx) => cx.stop_propagation())
      .tooltip(tip)
      .on_click(() => host.run(cmd, { pane: me, ...args }))
      .child(txt(glyph, 12, danger ? "#e6a08f" : P.cream, 800));
    const where = folder(p.cwd);
    return base.id(`entete-${me}`)
      .on_click(() => host.run("pane.focus", { pane: me }))
      .when(p.focused, (el) => el.child(div().absolute().left(0).right(0).bottom(0).h(2).bg(P.goldHi)))
      .child(h_flex().absolute().left(10).right(8).top(0).bottom(2).gap(8).items_center()
        .when(Boolean(hero), (el) => el.child(portrait(hero, 24)))
        .child(div().flex_none().font_family(TITRE).font_weight(700).text_size(13)
          .text_color(p.focused ? P.goldHi : P.cream).child(hero ? heroLine(hero) : (p.title || t("scroll"))))
        .when(Boolean(hero?.prog), (el) => el.child(txt(`· ${hero.prog}`, 13, P.muted, 700).flex_none()))
        .when(Boolean(st), (el) => el.child(h_flex().flex_none().gap(5).items_center().px(7).h(19).rounded(10)
          .bg("#0e0a08aa").border(1).border_color(TONE[st] ?? P.dim)
          .child(div().w(7).h(7).rounded(4).bg(TONE[st] ?? P.dim))
          .child(txt(t("status")[st] ?? "", 12, TONE[st] ?? P.muted, 800))))
        .child(txt(`${where}${p.branch ? `  ⎇ ${p.branch}` : ""}`, 12, P.dim, 700).flex_1().min_w(0).truncate())
        .child(h_flex().flex_none().gap(3)
          .child(btn("◫", t("splitR"), "pane.split", { direction: "right" }))
          .child(btn("⊟", t("splitD"), "pane.split", { direction: "down" }))
          .child(btn("⤢", t("zoom"), "pane.zoom", {}))
          .child(btn("✕", t("close"), "pane.close", {}, true))));
  }
}

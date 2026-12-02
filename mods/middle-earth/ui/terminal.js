// The demo's terminal (role "terminal"): an invented Claude Code session under Gandalf's pane
// header, so a screenshot shows no one's real work.

import { div } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { P, TITRE, txt, portrait, heroLine, TONE } from "./kit.js";
import { DEMO_SESSION } from "../adapters/demo.js";
import { t, lang } from "./i18n.js";

const MONO = "JetBrains Mono";
const COLOR = { user: "#f3e6c4", text: "#ecdfc4", tool: "#7f9fc8", dim: "#927d5e", ok: "#93b265", warn: "#e2ae4a" };

export default class Terminal {
  constructor(src) { /** @type {import("../core/ports.js").Source} */ this.src = src; }

  init() {}

  render() {
    const hero = this.src.hero("demo-0", { name: "Claude Code" }, "claude-code");
    const lines = DEMO_SESSION[lang()] ?? DEMO_SESSION.fr;
    return v_flex().size_full().bg("#17120d").border(2).border_color("#e2ae4a")
      .child(div().relative().h(30).flex_none().bg(P.leather)
        .child(div().absolute().left(0).right(0).bottom(0).h(2).bg(P.goldHi))
        .child(h_flex().absolute().left(10).right(8).top(0).bottom(2).gap(8).items_center()
          .child(portrait(hero, 24))
          .child(div().font_family(TITRE).font_weight(700).text_size(13).text_color(P.goldHi).child(heroLine(hero)))
          .child(txt("· Claude Code", 13, P.muted, 700))
          .child(h_flex().gap(5).items_center().px(7).h(19).rounded(10).bg("#0e0a08aa").border(1).border_color(TONE.working)
            .child(div().w(7).h(7).rounded(4).bg(TONE.working))
            .child(txt(t("status").working, 12, TONE.working, 800)))
          .child(txt("~/quetes/anneau  ⎇ quete/anneau", 12, P.dim, 700).flex_1())))
      .child(v_flex().flex_1().px(16).py(12).gap(3).children(lines.map(([k, s]) =>
        div().h(20).font_family(MONO).text_size(13).text_color(COLOR[k] ?? COLOR.text)
          .when(k === "user", (el) => el.bg("#2a2118").px(4))
          .child(s || " "))))
      .child(div().px(16).pb(12).child(div().font_family(MONO).text_size(13).text_color("#e2ae4a").frames(["✻ Forging…", "✶ Forging…", "✳ Forging…", "✢ Forging…"], 300)));
  }
}

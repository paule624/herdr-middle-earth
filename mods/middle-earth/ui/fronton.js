// The top bar: a tooled leather band with a gold rule. Crest and title, the Company (a
// medallion per hero with its status jewel), an alert when a hero calls for aid, then the sun
// or the moon and the clock. The band drags the window.

import { div, image } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { P, DECO, TITRE, art, txt, portrait, gem, hhmm, isNight } from "./kit.js";
import { t, detectLang } from "./i18n.js";

export default class Fronton {
  constructor(src) { /** @type {import("../core/ports.js").Source} */ this.src = src; }

  init(_p, cx) {
    detectLang(cx);
    this.src.keep();
    cx.timer.every(1500, () => this.src.keep());
    this.now = new Date();
    cx.timer.every(20000, (cx) => { const d = new Date(); if (hhmm(d) !== hhmm(this.now)) { this.now = d; cx.notify(); } });
  }

  render() {
    const list = this.src.agents();
    const working = list.filter((a) => a.status === "working").length;
    const waiting = list.filter((a) => a.status === "blocked");
    const night = isNight(this.now);
    const stop = (el) => el.on_mouse_down("left", (_e, cx) => cx.stop_propagation());

    const company = h_flex().flex_none().gap(8).items_center().h(36).pl(6).pr(12).rounded(18)
      .bg(P.leatherLo).border(1).border_color(P.goldLo)
      .child(h_flex().gap(3).items_center().children(list.slice(0, 9).map((a) => {
        const h = this.src.hero(a.address, a.program, a.app);
        return stop(div().id(`f-${a.address}`).relative().flex_none().w(22).h(28).cursor_pointer()
          .tooltip(`${h.name} · ${t("status")[a.status] ?? ""}`)
          .on_click(() => this.src.act("agent.focus", { terminal: a.address }))
          .child(portrait(h, 27))
          .child(div().absolute().right(-1).bottom(-1).child(gem(a.status, `f-${a.address}`, 9))));
      })))
      .child(v_flex().gap(0)
        .child(div().font_family(TITRE).font_weight(700).text_size(11).text_color(P.gold).child(t("company").toUpperCase()))
        .child(txt(list.length ? t("onRoad", working, list.length) : t("noHero"), 13, P.cream, 700)));

    const alert = waiting.length === 0 ? null : (() => {
      const first = waiting[0];
      const h = this.src.hero(first.address, first.program, first.app);
      return stop(h_flex().id("appel").flex_none().gap(7).items_center().h(32).px(12).rounded(16).cursor_pointer()
        .bg("#5a1a14").border(1).border_color(P.blocked)
        .loop("opacity", { from: 0.7, to: 1, period: 1100 })
        .hover((s) => s.bg("#6e231a"))
        .tooltip(t("alertTip"))
        .on_click(() => this.src.act("agent.focus", { terminal: first.address }))
        .child(div().font_family(DECO).font_weight(700).text_size(16).text_color(P.goldHi).child("!"))
        .child(txt(waiting.length > 1 ? t("alerts", waiting.length) : t("alert", h.name), 14, P.cream, 800)));
    })();

    return div().size_full().relative().overflow_hidden()
      .bg(P.leather)
      .child(div().absolute().left(0).right(0).top(0).h(26).bg("#ffffff06"))
      .child(div().absolute().left(0).right(0).bottom(3).h(1).bg(P.goldLo))
      .child(div().absolute().left(0).right(0).bottom(0).h(2).bg(P.gold))
      .child(h_flex().absolute().left(0).right(0).top(0).bottom(4).pl(84).pr(16).gap(14).items_center()
        .child(image(art("anneau").replace(".svg", ".png")).w(40).h(40).flex_none())
        .child(v_flex().flex_none().gap(0)
          .child(div().font_family(DECO).font_weight(700).text_size(19).text_color(P.goldHi).child(t("title")))
          .child(div().font_family(TITRE).font_weight(700).text_size(10).text_color(P.muted).child(t("subtitle").toUpperCase())))
        .child(div().flex_1())
        .child(company)
        .when(Boolean(alert), (el) => el.child(alert))
        .child(div().flex_1())
        .child(h_flex().flex_none().gap(8).items_center()
          .child(image(art(night ? "lune" : "soleil")).w(22).h(22))
          .child(div().font_family(TITRE).font_weight(700).text_size(18).text_color(P.cream).child(hhmm(this.now)))));
  }
}


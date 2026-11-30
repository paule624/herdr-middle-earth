// The command panel, under the realms: the minimap (click to travel; the gold frame is what the
// map shows), the Animations switch, and the chosen hero (the focused agent) with Go and Next.

import { div, image } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { run, shared, setShared, settings, agents } from "herdr";
import { P, ART, TITRE, DECO, txt, title, fleuron, portrait, gem, TONE, heroOf, lesAgents, agir, zoom, heroKind } from "./kit.js";
import { WORLD } from "./terre-data.js";
import { animOn } from "./carte.js";
import { BUILDINGS } from "./monde.js";
import { VILLAGE } from "./village-data.js";
import { t } from "./i18n.js";

export default class Commande {
  init() { this.w = 240; }

  render() {
    const mw = Math.max(120, this.w - 28);
    const k = mw / WORLD.w;
    const mh = Math.round(WORLD.h * k);
    const pos = /** @type {Record<string, [number, number, string]>} */ (shared("tdm.pos") ?? {});
    const units = lesAgents().filter((a) => pos[a.address]).map((a) => ({
      a, h: heroOf(a.address, a.program, a.app), pos: { x: pos[a.address][0], y: pos[a.address][1] }, doing: pos[a.address][2],
    }));
    const view = /** @type {{ x: number, y: number, w: number, h: number } | null} */ (shared("tdm.view"));
    const fa = lesAgents().find((a) => a.focused);
    const sel = units.find((u) => u.a.focused) ?? (fa ? { a: fa, h: heroOf(fa.address, fa.program, fa.app), doing: fa.status } : null);
    const on = animOn();

    const minimap = div().id("minicarte").relative().w(mw).h(mh).flex_none().cursor_pointer()
      .border(1).border_color(P.goldLo)
      .on_mouse_down("left", (e, cx) => {
        cx.stop_propagation();
        const z = zoom();
        const lx = (e.local_position?.x ?? 0) / z, ly = (e.local_position?.y ?? 0) / z;
        setShared("tdm.goto", { x: lx / k, y: ly / k, at: Date.now() });
      })
      .child(image(`${ART}/terre/minicarte.png`).absolute().left(0).top(0).w(mw).h(mh))
      .children(BUILDINGS.filter((b) => !["puits", "panneau", "etal1", "etal2"].includes(b.k)).map((b) => {
        const [bw, bh] = VILLAGE[b.k];
        return div().absolute().left(Math.round((b.x + bw / 2) * k) - 2).top(Math.round((b.y - bh / 3) * k) - 2)
          .w(5).h(5).bg(P.goldHi).border(1).border_color(P.leatherLo);
      }))
      .children(units.map((u) => div().absolute().left(Math.round(u.pos.x * k) - 2).top(Math.round(u.pos.y * k) - 4)
        .w(5).h(5).rounded(3).bg(TONE[u.a.status] ?? P.dim).border(1).border_color(u.a.focused ? P.goldHi : "#000000aa")))
      .when(Boolean(view), (el) => el.child(div().absolute()
        .left(Math.round(view.x * k)).top(Math.round(view.y * k))
        .w(Math.min(mw, Math.round(view.w * k))).h(Math.min(mh, Math.round(view.h * k)))
        .border(1).border_color(P.goldHi)));

    const toggle = h_flex().id("animations").flex_none().h(26).px(10).gap(7).items_center().justify_center().cursor_pointer().rounded(3)
      .bg(P.parchHi).border(1).border_color(P.parchEdge).hover((s) => s.border_color(P.gold))
      .on_click(() => setShared("tdm.anim", !on))
      .child(gem(on ? "working" : "idle", "anim", 9))
      .child(div().font_family(TITRE).font_weight(700).text_size(12).text_color(P.ink).child(t("anim")))
      .child(div().font_family(TITRE).font_weight(700).text_size(12).text_color(on ? "#3c7a2c" : P.inkFaint).child(on ? t("yes") : t("no")));

    const btn = (id, label, fn) => h_flex().id(id).flex_1().h(28).items_center().justify_center().cursor_pointer().rounded(3)
      .bg(P.leatherHi).border(1).border_color(P.goldLo).hover((s) => s.border_color(P.goldHi).bg("#3e2c1f"))
      .active((s) => s.bg(P.leatherLo))
      .on_click(fn)
      .child(div().font_family(TITRE).font_weight(700).text_size(13).text_color(P.cream).child(label));

    const card = !sel ? v_flex().flex_1().items_center().justify_center().child(txt(t("noneChosen"), 13, P.inkFaint, 700)) : (() => {
      const { a, h } = sel;
      const st = a.status;
      return v_flex().gap(8)
        .child(h_flex().gap(10).items_start()
          .child(div().flex_none().p(4).rounded(3).bg(P.leather).border(2).border_color(P.goldLo)
            .child(portrait(h, 76)))
          .child(v_flex().flex_1().min_w(0).gap(2)
            .child(div().font_family(DECO).font_weight(700).text_size(18).text_color(P.ink).child(h.name))
            .child(txt(h.epithet, 13, P.inkSoft, 800))
            .child(txt(heroKind(h), 12, P.inkFaint, 700))
            .child(txt(h.prog, 12, P.inkFaint, 700))
            .child(h_flex().gap(5).items_center().pt(2)
              .child(gem(st, `sel-${a.address}`, 9))
              .child(txt(t("status")[st] ?? "", 13, st === "idle" ? P.inkSoft : (TONE[st] ?? P.inkSoft), 800)))))
        .when(Boolean(t("doing")[sel.doing]), (el) => el.child(h_flex().gap(6).items_center().px(8).py(4).rounded(2).bg(P.leather).border(1).border_color(P.goldLo)
          .child(div().font_family(TITRE).font_weight(700).text_size(12).text_color(P.gold).child(`${t("activity")} :`))
          .child(txt(t("doing")[sel.doing], 13, P.cream, 800).truncate())))
        .child(div().px(8).py(4).rounded(2).bg("#e2cc9a").border(1).border_color(P.parchEdge)
          .child(txt(`${t("questLabel")} : ${/^\d+$/.test(a.tab_name ?? "") ? (String(a.title ?? "").replace(/^[^\p{L}\p{N}]+/u, "").trim() || a.tab_name) : (a.tab_name || "…")}`, 12, P.ink, 700).truncate()))
        .child(h_flex().gap(8)
          .child(btn("aller", t("go"), () => agir("agent.focus", { terminal: a.address })))
          .child(btn("suivant", `${t("next")}  »`, () => agir("agent.next", {}))));
    })();

    return v_flex().id("commande").size_full().relative().overflow_hidden().bg(P.parch)
      .on_size_change((size, cx) => {
        const z = zoom();
        const w = Math.round(size.width / z);
        if (w !== this.w) { this.w = w; cx.notify(); }
      })
      .child(div().absolute().left(0).top(0).right(0).bottom(0).border(3).border_color(P.leatherHi))
      .child(div().absolute().left(5).top(5).right(5).bottom(5).border(1).border_color(P.goldLo))
      .child(v_flex().id("commande-contenu").size_full().px(14).py(12).gap(7).overflow_y_scroll()
        .child(v_flex().items_center().gap(2)
          .child(title(t("map"), 15, P.ink))
          .child(fleuron(P.goldLo, 100)))
        .child(h_flex().justify_center().child(minimap))
        .child(h_flex().justify_center().child(toggle))
        .child(v_flex().items_center().gap(2).pt(2)
          .child(title(t("chosen"), 15, P.ink))
          .child(fleuron(P.goldLo, 100)))
        .child(card));
  }
}


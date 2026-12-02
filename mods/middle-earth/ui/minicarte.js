// The minimap, bottom right of the map (ui/carte.js): all of Middle-earth, its halls, the heroes in
// their status' colour, and a gold frame on what the map shows.

import { div, image } from "gpui-kit";
import { P, ART, TONE, zoom } from "./kit.js";
import { WORLD } from "../data/terre-data.js";
import { VILLAGE } from "../data/village-data.js";
import { BUILDINGS } from "../core/monde.js";

/** @typedef {import("./carte.js").default} Carte */

/** The minimap, bottom right of the map: all of Middle-earth, its halls, the heroes in their
 *  status' colour, and a gold frame on what the map shows. Click it to travel, or drag the frame.
 *  Half transparent until the pointer is over it. @param {Carte} m */
export function minimap(m, units, cam) {
  const mw = Math.max(150, Math.min(220, m.W - 380 - 60)), k = mw / WORLD.w, mh = Math.round(WORLD.h * k);
  // half seen through, so that it hides nothing of the map; whole under the pointer and while its frame is dragged
  return div().id("minicarte-cadre").absolute().right(12).bottom(12).p(3).rounded(3).bg("#1a120ce0").border(1).border_color(P.goldLo)
    .opacity(m.drag?.mini ? 1 : 0.5).hover((el) => el.opacity(1))
    .child(div().id("minicarte").relative().w(mw).h(mh).cursor_pointer().overflow_hidden()
      .on_mouse_down("left", (e, cx) => {
        cx.stop_propagation();                                 // not the start of a drag of the map
        const z = zoom(), lx = e.local_position?.x ?? 0, ly = e.local_position?.y ?? 0;
        m.centerOn(lx / z / k, ly / z / k);
        // the frame then follows the pointer until the button is let go, even off the minimap
        m.drag = { mini: { x: (e.position?.x ?? 0) - lx, y: (e.position?.y ?? 0) - ly, k, moved: false } };
        cx.notify();
      })
      .child(image(`${ART}/terre/minicarte.png`).absolute().left(0).top(0).w(mw).h(mh))
      .children(BUILDINGS.filter((b) => !["puits", "panneau", "etal1", "etal2"].includes(b.k)).map((b) => {
        const [bw, bh] = VILLAGE[b.k];
        return div().absolute().left(Math.round((b.x + bw / 2) * k) - 2).top(Math.round((b.y - bh / 3) * k) - 2)
          .w(5).h(5).bg(P.goldHi).border(1).border_color(P.leatherLo);
      }))
      .children(units.map((u) => div().absolute().left(Math.round(u.x * k) - 2).top(Math.round(u.y * k) - 4)
        .w(5).h(5).rounded(3).bg(TONE[u.a.status] ?? P.dim).border(1).border_color(u.a.focused ? P.goldHi : "#000000aa")))
      .child(div().absolute().left(Math.round(cam.x * k)).top(Math.round(cam.y * k))
        .w(Math.min(mw, Math.round(m.W * k))).h(Math.min(mh, Math.round(m.H * k))).border(1).border_color(P.goldHi)));
}

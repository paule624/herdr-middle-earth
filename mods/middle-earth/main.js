// Middle-earth: the Fellowship on a pixel-art map of Middle-earth, for Herdr.
// One mod, several roles (props.role):
//   fronton   the top bar: crest, the Company, calls for aid, sun or moon, clock
//   registre  the left column: realms (spaces) with banners, their quests (tabs) and heroes
//   carte     the map (top right): Middle-earth, where every agent walks, waits, camps or arrives
//   commande  under the realms: the chosen hero (card, level and deeds, choice of the character), the Animations switch
//   terminal  the demo's invented Claude Code session (with "demo": true everywhere: see adapters/demo.js)
//   pane      a pane's header: the hero working in it, its status, its folder

import { View, div } from "gpui-kit";
import { host, herdr } from "./adapters/herdr.js";
import { demo } from "./adapters/demo.js";
import Fronton from "./ui/fronton.js";
import Registre from "./ui/registre.js";
import Carte from "./ui/carte.js";
import PaneHead from "./ui/pane.js";
import Commande from "./ui/commande.js";
import Terminal from "./ui/terminal.js";

const ROLES = { fronton: Fronton, registre: Registre, carte: Carte, commande: Commande, terminal: Terminal, pane: PaneHead };

export default class TerresLointaines extends View {
  init(p, cx) {
    const pr = host.props() ?? p ?? {};
    // where its agents come from: the demo's invented Fellowship, or Herdr's terminals
    const src = pr.demo ? demo : herdr;
    const R = ROLES[pr.role] ?? (pr.pane ? PaneHead : null);
    this.role = R ? new R(src) : null;
    this.role?.init?.(pr, cx);
    // No role (herdr-app check): every role at once, so the check covers them all.
    if (!this.role) this.all = Object.values(ROLES).map((K) => { const r = new K(src); r.init?.(pr, cx); return r; });
  }

  render(cx) {
    if (!this.role) return div().flex().flex_col().size_full().children(this.all.map((r) => div().h(240).child(r.render(cx))));
    return this.role.render(cx);
  }
}

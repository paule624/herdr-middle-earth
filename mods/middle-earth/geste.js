// A gesture played frame by frame in a small view of its own: its timer redraws these few stacked
// images and nothing else. The map holds one such view per hero at work or walking, and per foe or
// dummy answering a hero's blows (carte.js); it is never redrawn for a gesture, which lets one run
// at its full pace. The heroes' frames are drawn by tools/gestes.py.

import { View, div, image } from "gpui-kit";
import { window as appWindow } from "herdr";
import { GAP } from "./data/gestes-data.js";

const TICK = 33;

/**
 * An image, or frame k of the n of a strip (tools/gestes.py: side by side, GAP px apart), in its box.
 * @typedef {{ src: string, x: number, y: number, w: number, h: number, k?: number, n?: number }} Cadre
 */

/** Frame k of the strip src (n frames of w x h): the strip seen through a box the size of one frame. */
export const cell = (src, k, n, w, h) => div().relative().w(w).h(h).overflow_hidden()
  .child(image(src).absolute().left(-k * (w + GAP)).top(0).w(n * w + (n - 1) * GAP).h(h));

/** The n frames of a strip, for a view, all in the same box. @returns {Cadre[]} */
export const cadres = (src, n, w, h, x = 0, y = 0) => Array.from({ length: n }, (_, k) => ({ src, k, n, x, y, w, h }));

/**
 * @typedef {object} GesteProps
 * @property {Cadre[]} frames   the images, each in its box
 * @property {number[]} seq     which image shows at each step of the cycle
 * @property {number} fps       steps a second
 * @property {number} w         the view's box (0 x 0 for images hung from a point)
 * @property {number} h
 * @property {number} phase     ms, so that two heroes do not move as one; a foe takes its hero's
 * @property {boolean} on       false: hold the first step (off screen)
 * @property {{ src: string, size: number, trail: number, pts: number[] }} [suit]  a light that rides a point
 *   of the frames (x, y per image, -1: none): the gear of a ranked hero (quete.js), with fading copies behind it
 */

export class Geste extends View {
  /** @param {GesteProps} p */
  init(p, cx) {
    this.p = p;
    this.s = this.step();
    this.k = p.seq[this.s];
    cx.timer.every(TICK, (cx) => {
      if (!this.p.on || appWindow()?.visible === false) return;
      const s = this.step(), k = this.p.seq[s];
      if (k !== this.k) { this.s = s; this.k = k; cx.notify(); }
    });
  }

  /** @param {GesteProps} p */
  update(p) { this.p = p; this.s = this.step(); this.k = p.seq[this.s]; }

  /** Where the cycle is now. */
  step() {
    const { seq, fps, phase, on } = this.p;
    if (!on) return 0;
    const s = Math.floor(((Date.now() + phase) / 1000) * fps) % seq.length;
    return s < 0 ? s + seq.length : s;                   // a phase may start the cycle a moment from now
  }

  render() {
    const { frames, seq, w, h, suit } = this.p;
    const light = [];
    if (suit) {
      // where the point was on the steps before, fainter and smaller the older; then where it is
      for (let j = suit.trail; j >= 0; j--) {
        const i = seq[(this.s - j + seq.length * (suit.trail + 1)) % seq.length];
        const x = suit.pts[2 * i], y = suit.pts[2 * i + 1];
        if (x === undefined || x < 0) continue;
        const z = Math.round(suit.size * (1 - j / (suit.trail + 2)));
        light.push(image(suit.src).absolute().left(x - Math.round(z / 2)).top(y - Math.round(z / 2)).w(z).h(z)
          .opacity(j ? 0.6 * (1 - j / (suit.trail + 1)) : this.s % 2 ? 1 : 0.8));
      }
    }
    // every frame stays mounted where it is (its strip loaded once), one is shown: nothing moves
    // from one frame to the next, only what is seen
    return div().relative().w(w).h(h)
      .children(frames.map((f, i) => div().absolute().left(f.x).top(f.y).opacity(i === this.k ? 1 : 0)
        .child(cell(f.src, f.k ?? 0, f.n ?? 1, f.w, f.h))))
      .children(light);
  }
}

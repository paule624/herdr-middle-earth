// A gesture played frame by frame in a small view of its own: its timer redraws these few stacked
// images and nothing else. The map holds one such view per hero at work or walking, and per foe or
// dummy answering a hero's blows (carte.js); it is never redrawn for a gesture, which lets one run
// at its full pace. The heroes' frames are drawn by tools/gestes.py.

import { View, div, image } from "gpui-kit";
import { shared, window as appWindow } from "herdr";

const TICK = 33;

/**
 * @typedef {object} GesteProps
 * @property {{ src: string, x: number, y: number, w: number, h: number }[]} frames  the images, each in its box
 * @property {number[]} seq     which image shows at each step of the cycle
 * @property {number} fps       steps a second
 * @property {number} w         the view's box (0 x 0 for images hung from a point)
 * @property {number} h
 * @property {number} phase     ms, so that two heroes do not move as one; a foe takes its hero's
 * @property {boolean} on       false: hold the first step (off screen)
 */

export class Geste extends View {
  /** @param {GesteProps} p */
  init(p, cx) {
    this.p = p;
    this.k = this.step();
    cx.timer.every(TICK, (cx) => {
      if (!this.p.on || shared("tdm.anim") === false || appWindow()?.visible === false) return;
      const k = this.step();
      if (k !== this.k) { this.k = k; cx.notify(); }
    });
  }

  /** @param {GesteProps} p */
  update(p) { this.p = p; this.k = this.step(); }

  step() {
    const { seq, fps, phase, on } = this.p;
    if (!on) return seq[0];
    const k = Math.floor(((Date.now() + phase) / 1000) * fps) % seq.length;
    return seq[k < 0 ? k + seq.length : k];              // a phase may start the cycle a moment from now
  }

  render() {
    const { frames, w, h } = this.p;
    // every image stays mounted (so it is loaded once), one is shown
    return div().relative().w(w).h(h)
      .children(frames.map((f, i) => image(f.src).absolute().left(f.x).top(f.y).w(f.w).h(f.h).opacity(i === this.k ? 1 : 0)));
  }
}

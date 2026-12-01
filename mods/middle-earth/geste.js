// One hero's gesture (tools/gestes.py), played frame by frame in a small view of its own: its
// timer redraws these few stacked images and nothing else. The map holds one such view per hero
// at work (carte.js) and is never redrawn for a gesture, which lets it run at its full pace.

import { View, div, image } from "gpui-kit";
import { shared, window as appWindow } from "herdr";

const TICK = 33;

/**
 * @typedef {object} GesteProps
 * @property {string} dir     folder of the frames
 * @property {string} name    gesture: frames are <name>-<k><sfx>.png
 * @property {string} sfx     "" by day, "-n" at night
 * @property {number} n       frames
 * @property {number} fps     frames a second
 * @property {number} w       frame box on screen
 * @property {number} h
 * @property {number} phase   ms, so that two heroes do not swing as one
 * @property {boolean} on     false: hold the first frame (off screen)
 */

export class Geste extends View {
  /** @param {GesteProps} p */
  init(p, cx) {
    this.p = p;
    this.k = this.frame();
    cx.timer.every(TICK, (cx) => {
      if (!this.p.on || shared("tdm.anim") === false || appWindow()?.visible === false) return;
      const k = this.frame();
      if (k !== this.k) { this.k = k; cx.notify(); }
    });
  }

  /** @param {GesteProps} p */
  update(p) { this.p = p; this.k = this.frame(); }

  frame() {
    const { n, fps, phase, on } = this.p;
    return on ? Math.floor(((Date.now() + phase) / 1000) * fps) % n : 0;
  }

  render() {
    const { dir, name, sfx, n, w, h } = this.p;
    // every frame stays mounted (so it is loaded once), one is shown
    return div().relative().w(w).h(h)
      .children(Array.from({ length: n }, (_, i) => image(`${dir}/${name}-${i}${sfx}.png`).absolute().left(0).top(0).w(w).h(h).opacity(i === this.k ? 1 : 0)));
  }
}

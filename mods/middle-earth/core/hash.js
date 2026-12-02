/** A stable hash of a string (FNV-1a, 32 bits): what should look random but stay the same, such as
 *  which foe a hero meets or where it walks. */
export function hash(s) {
  let h = 2166136261;
  for (const c of String(s ?? "")) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); }
  return h >>> 0;
}

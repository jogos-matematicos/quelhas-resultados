export function emW([b, c]) {
  if (!b.length) return true;
  if (b[0] >= 4) return true;
  const y = b.filter((m) => m === 3).length;
  const x = b.length - y;
  if (y >= 4) return true;
  if (y === 0) return !(c <= 2 * x - 1 && (2 * x - 1 - c) % 4 <= 1);
  const t = 2 * x + y - 1;
  return !(c <= t && (t - c) % 4 === 0);
}

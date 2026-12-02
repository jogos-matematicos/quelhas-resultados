export function normal(blocos, c) {
  const b = [];
  for (const m of blocos) {
    if (m >= 2) b.push(m);
    else if (m === 1) c++;
  }
  b.sort((x, y) => y - x);
  return [b, c];
}

export function jogadasV([b, c]) {
  const out = new Map();
  const juntar = (s) => out.set(s[0].join(',') + '|' + s[1], s);
  if (c > 0) juntar([b, c - 1]);
  for (let i = 0; i < b.length; i++) {
    if (i && b[i] === b[i - 1]) continue;
    const m = b[i];
    const resto = b.slice(0, i).concat(b.slice(i + 1));
    for (let a = 0; a <= (m - 1) / 2; a++) juntar(normal(resto.concat(a, m - 1 - a), c));
  }
  return [...out.values()];
}

export function solver(escolhas) {
  const memo = new Map();
  function hGanha(s) {
    if (!s[0].length) return true;
    const k = s[0].join(',') + '|' + s[1];
    let r = memo.get(k);
    if (r !== undefined) return r;
    r = escolhas(s).some(([i, f]) => {
      const [b, c] = s;
      const depois = normal(b.slice(0, i).concat(b.slice(i + 1), f), c);
      const v1 = jogadasV(depois);
      return v1.length > 0 && v1.every((t) => {
        const v2 = jogadasV(t);
        return v2.length > 0 && v2.every(hGanha);
      });
    });
    memo.set(k, r);
    return r;
  }
  return { hGanha, doisXn: (n) => jogadasV([[n], 0]).every(hGanha) };
}

export const todas = (fs) => ([b]) => {
  const out = [];
  for (let i = 0; i < b.length; i++) {
    if (i && b[i] === b[i - 1]) continue;
    for (const f of fs) if (b[i] - f >= 2) out.push([i, f]);
  }
  return out;
};

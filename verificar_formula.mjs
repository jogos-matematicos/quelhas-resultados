import { jogadasV, normal } from './jogo_numeros.mjs';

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

function boaJogada([b, c]) {
  for (let i = 0; i < b.length; i++) {
    if (i && b[i] === b[i - 1]) continue;
    for (const f of [0, 1, 2]) {
      if (b[i] - f < 2) continue;
      const v1 = jogadasV(normal(b.slice(0, i).concat(b.slice(i + 1), f), c));
      if (v1.length && v1.every((t) => { const v2 = jogadasV(t); return v2.length > 0 && v2.every(emW); })) return true;
    }
  }
  return false;
}

const [maxBloco, maxGrandes, maxY, maxX, maxC] = (process.argv[2] || '16,3,7,10,26').split(',').map(Number);

function* grandes(n, max) {
  yield [];
  if (!n) return;
  for (let m = max; m >= 4; m--) for (const r of grandes(n - 1, m)) yield [m, ...r];
}

let casos = 0;
const falhas = [];
const t0 = Date.now();
for (const g of grandes(maxGrandes, maxBloco)) {
  for (let y = 0; y <= maxY; y++) for (let x = 0; x <= maxX; x++) for (let c = 0; c <= maxC; c++) {
    const s = [[...g, ...Array(y).fill(3), ...Array(x).fill(2)], c];
    if (!s[0].length || !emW(s)) continue;
    casos++;
    if (!boaJogada(s) && falhas.length < 20) falhas.push(s[0].join('+') + '/c' + c);
  }
}
console.log('limites: bloco', maxBloco, 'grandes', maxGrandes, 'treses', maxY, 'dois', maxX, 'colunas', maxC);
console.log('posicoes verificadas:', casos, '| sem jogada que fique na formula:', falhas.length, falhas.join(' '), '|', (Date.now() - t0) / 1000, 's');

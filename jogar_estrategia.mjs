import { emW } from './verificar_formula_base.mjs';
import { jogadasV, normal } from './jogo_numeros.mjs';

let n = 0;

function colunas(cima, baixo) {
  return Array.from({ length: n }, (_, i) => ((cima >> i) & 1) | (((baixo >> i) & 1) << 1));
}

function corridas(cima, baixo) {
  const cols = colunas(cima, baixo);
  const blocos = [];
  let i = 0;
  while (i < n) {
    if (cols[i] !== 3) { i++; continue; }
    let j = i;
    while (j + 1 < n && cols[j + 1] === 3) j++;
    blocos.push([i, j - i + 1]);
    i = j + 1;
  }
  return blocos;
}

function linhasPrivadas(cima, baixo) {
  const cols = colunas(cima, baixo);
  const out = [];
  for (const bit of [1, 2]) {
    let i = 0;
    while (i < n) {
      if (cols[i] !== bit) { i++; continue; }
      let j = i;
      while (j + 1 < n && cols[j + 1] === bit) j++;
      if (j > i) out.push({ linha: bit, ini: i, len: j - i + 1 });
      i = j + 1;
    }
  }
  return out;
}

const mascara = (ini, len) => (2 ** len - 1) * 2 ** ini;
const temH = (r) => (r & (r >>> 1)) !== 0;

function jogadaH(cima, baixo) {
  const linhas = linhasPrivadas(cima, baixo);
  if (linhas.length > 1) throw new Error('mais do que uma linha privada');
  if (linhas.length === 1) {
    const l = linhas[0];
    const m = mascara(l.ini, l.len);
    return l.linha === 1 ? [cima - m, baixo] : [cima, baixo - m];
  }
  const blocos = corridas(cima, baixo);
  const tamanhos = blocos.filter((b) => b[1] >= 2).map((b) => b[1]);
  const sozinhas = blocos.filter((b) => b[1] === 1).length;
  if (!tamanhos.length) {
    if (temH(cima) || temH(baixo)) throw new Error('sem jogada da regra mas ha jogada legal');
    return null;
  }
  const ordem = blocos.filter((b) => b[1] >= 2).sort((a, b) => a[1] - b[1]);
  for (const [ini, m] of ordem) {
    for (const f of [0, 1, 2]) {
      if (m - f < 2) continue;
      const resto = blocos.filter((b) => b[1] >= 2 && b[0] !== ini).map((b) => b[1]);
      const v1 = jogadasV(normal(resto.concat(f), sozinhas));
      const boa = v1.length && v1.every((t) => { const v2 = jogadasV(t); return v2.length && v2.every(emW); });
      if (!boa) continue;
      const msk = mascara(ini, m - f);
      if ((cima & msk) !== msk || (baixo & msk) !== msk) throw new Error('jogada ilegal');
      return [cima - msk, baixo];
    }
  }
  throw new Error('a formula nao da jogada em ' + tamanhos.join('+') + ' c=' + sozinhas);
}

const memo = new Map();
function vVez(cima, baixo) {
  const chave = cima * 2 ** n + baixo;
  if (memo.has(chave)) return;
  memo.set(chave, true);
  const ambas = cima & baixo;
  if (!ambas) throw new Error('o Vertical fica sem jogada e ganha');
  for (let i = 0; i < n; i++) {
    if (!((ambas >> i) & 1)) continue;
    const c = cima - 2 ** i, b = baixo - 2 ** i;
    const r = jogadaH(c, b);
    if (r) vVez(r[0], r[1]);
  }
}

const MAX = +process.argv[2] || 18;
for (let k = 5; k <= MAX; k++) {
  n = k;
  memo.clear();
  try {
    vVez(2 ** n - 1, 2 ** n - 1);
    console.log('n=' + n + ': o Horizontal ganha contra todas as jogadas (' + memo.size + ' posicoes)');
  } catch (e) {
    console.log('n=' + n + ': FALHA ' + e.message);
    break;
  }
}

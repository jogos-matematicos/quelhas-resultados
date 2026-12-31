(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module && module.exports) module.exports = api;
  else root.SmallSolver = api;
})(typeof self !== "undefined" ? self : typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const MAX_CELLS = 96;
  const FIRST_SHAPE = 64;
  const RECORD = 8;
  const MAX_CODES = RECORD - 1;
  const MAX_TABLE_BITS = 20;
  const MAX_SHAPES = 1 << 20;
  const MAX_KID_INTS = 1 << 24;
  const EXACT_CELLS = 11;
  const OVERFLOW = { overflow: true };

  function create() {
    let shapeCap, shapeCount, shapeKeys, shapeSlots, slotMask, bound, exact, selfT, kidStart, pool, poolUsed, sizes, runCount;
    let table, tableBits, tableUsed, longTable;
    const stats = { nodes: 0, resets: 0 };

    function reset() {
      shapeCap = 4096;
      shapeCount = FIRST_SHAPE;
      shapeKeys = new Int32Array(shapeCap * 4);
      slotMask = shapeCap * 2 - 1;
      shapeSlots = new Int32Array(slotMask + 1);
      bound = new Int8Array(shapeCap * 2);
      exact = new Uint8Array(shapeCap);
      selfT = new Uint8Array(shapeCap);
      kidStart = new Int32Array(shapeCap * 2);
      pool = new Int32Array(1 << 16);
      poolUsed = 1;
      sizes = new Uint8Array(shapeCap);
      runCount = new Uint8Array(shapeCap * 2);
      for (let u = 1; u < FIRST_SHAPE; u++) {
        bound[2 * u] = -1;
        bound[2 * u + 1] = 1;
        exact[u] = 1;
        sizes[u] = 2;
        runCount[2 * u + 1] = 1;
      }
      tableBits = 14;
      table = new Int32Array(RECORD << tableBits);
      tableUsed = 0;
      longTable = new Map();
    }

    function hash4(a, b, c, d) {
      let h = Math.imul(a, 0x9e3779b1) ^ Math.imul(b, 0x85ebca6b);
      h = Math.imul(h ^ (h >>> 15), 0xc2b2ae35) ^ Math.imul(c, 0x27d4eb2f);
      h = Math.imul(h ^ (h >>> 13), 0x165667b1) ^ d;
      h = Math.imul(h ^ (h >>> 16), 0x9e3779b1);
      return h ^ (h >>> 15);
    }

    function growShapes() {
      if (shapeCap >= MAX_SHAPES) throw OVERFLOW;
      shapeCap *= 2;
      const grow = (old, size) => {
        const next = new old.constructor(size);
        next.set(old);
        return next;
      };
      shapeKeys = grow(shapeKeys, shapeCap * 4);
      bound = grow(bound, shapeCap * 2);
      exact = grow(exact, shapeCap);
      sizes = grow(sizes, shapeCap);
      runCount = grow(runCount, shapeCap * 2);
      kidStart = grow(kidStart, shapeCap * 2);
      selfT = grow(selfT, shapeCap);
      slotMask = shapeCap * 2 - 1;
      shapeSlots = new Int32Array(slotMask + 1);
      for (let id = FIRST_SHAPE; id < shapeCount; id++) {
        const k = id * 4;
        let s = hash4(shapeKeys[k], shapeKeys[k + 1], shapeKeys[k + 2], shapeKeys[k + 3]) & slotMask;
        while (shapeSlots[s]) s = (s + 1) & slotMask;
        shapeSlots[s] = id;
      }
    }

    const cellR = new Int32Array(MAX_CELLS);
    const cellC = new Int32Array(MAX_CELLS);
    const best = new Int32Array(3);
    const cand = new Int32Array(3);
    const STRIDE = 128;
    const work = new Uint8Array(STRIDE * STRIDE);

    function measure(h, w, n) {
      for (let i = 0; i < n; i++) work[(cellR[i] + 1) * STRIDE + cellC[i] + 1] = 1;
      let lv = 0, uv = 0, lh = 0, uh = 0;
      for (let turn = 0; turn < 2; turn++) {
        const along = turn ? 1 : STRIDE;
        const across = turn ? STRIDE : 1;
        const lines = turn ? h : w;
        const len = turn ? w : h;
        let lo = 0, up = 0;
        for (let line = 1; line <= lines; line++) {
          let p = line * across + along;
          let run = 0, priv = 0, has = 0;
          for (let i = 0; i <= len; i++, p += along) {
            if (work[p]) {
              run++;
              if (work[p - across] || work[p + across]) priv = 0;
              else if (++priv === 2) has = 1;
            } else {
              if (run > 1) {
                up += ((run + 1) / 3) | 0;
                lo += has;
              }
              run = 0;
              priv = 0;
              has = 0;
            }
          }
        }
        if (turn) { lh = lo; uh = up; } else { lv = lo; uv = up; }
      }
      for (let i = 0; i < n; i++) work[(cellR[i] + 1) * STRIDE + cellC[i] + 1] = 0;
      return [lv, uv, lh, uh];
    }

    function internShape(n) {
      let r0 = 999, r1 = -1, c0 = 999, c1 = -1;
      for (let i = 0; i < n; i++) {
        const r = cellR[i], c = cellC[i];
        if (r < r0) r0 = r;
        if (r > r1) r1 = r;
        if (c < c0) c0 = c;
        if (c > c1) c1 = c;
      }
      let h = r1 - r0 + 1, w = c1 - c0 + 1;
      if (h === 1) return (w >> 1) * 2;
      if (w === 1) return (h >> 1) * 2 + 1;
      let t = 0;
      if (h > w) {
        t = 1;
        for (let i = 0; i < n; i++) {
          const r = cellR[i] - r0;
          cellR[i] = cellC[i] - c0;
          cellC[i] = r;
        }
        const x = h; h = w; w = x;
      } else {
        for (let i = 0; i < n; i++) { cellR[i] -= r0; cellC[i] -= c0; }
      }
      const variants = h === w ? 8 : 4;
      let bestT = 0, sameT = 0, first = true;
      for (let v = 0; v < variants; v++) {
        cand[0] = cand[1] = cand[2] = 0;
        const fr = v & 1, fc = v & 2, tr = v & 4;
        for (let i = 0; i < n; i++) {
          let r = cellR[i], c = cellC[i];
          if (fr) r = h - 1 - r;
          if (fc) c = w - 1 - c;
          const b = tr ? c * w + r : r * w + c;
          cand[b >> 5] |= 1 << (b & 31);
        }
        const d = first ? 1 : best[0] !== cand[0] ? (cand[0] > best[0] ? 1 : -1)
          : best[1] !== cand[1] ? (cand[1] > best[1] ? 1 : -1)
          : best[2] !== cand[2] ? (cand[2] > best[2] ? 1 : -1) : 0;
        if (d > 0) {
          best[0] = cand[0]; best[1] = cand[1]; best[2] = cand[2];
          bestT = tr ? 1 : 0;
          sameT = 0;
          first = false;
        } else if (d === 0 && (tr ? 1 : 0) !== bestT) sameT = 1;
      }
      const dims = h * 128 + w;
      let s = hash4(best[0], best[1], best[2], dims) & slotMask;
      let id;
      while ((id = shapeSlots[s]) !== 0) {
        const k = id * 4;
        if (shapeKeys[k] === best[0] && shapeKeys[k + 1] === best[1] && shapeKeys[k + 2] === best[2] && shapeKeys[k + 3] === dims) {
          return selfT[id] ? id * 2 : id * 2 + (t ^ bestT);
        }
        s = (s + 1) & slotMask;
      }
      if (shapeCount >= shapeCap) {
        growShapes();
        s = hash4(best[0], best[1], best[2], dims) & slotMask;
        while (shapeSlots[s]) s = (s + 1) & slotMask;
      }
      id = shapeCount++;
      shapeSlots[s] = id;
      const k = id * 4;
      shapeKeys[k] = best[0]; shapeKeys[k + 1] = best[1]; shapeKeys[k + 2] = best[2]; shapeKeys[k + 3] = dims;
      selfT[id] = sameT;
      const m = measure(h, w, n);
      const e = id * 2 + bestT;
      bound[e] = m[1] - m[2];
      bound[e ^ 1] = m[3] - m[0];
      exact[id] = n <= EXACT_CELLS ? 0 : 2;
      sizes[id] = n;
      runCount[e] = m[1] + m[0];
      runCount[e ^ 1] = m[3] + m[2];
      return sameT ? id * 2 : id * 2 + (t ^ bestT);
    }

    const stack = new Int32Array(MAX_CELLS);
    const seen = new Int32Array(STRIDE * STRIDE);
    let mark = 0;

    function split(grid, cells, count, out) {
      mark++;
      for (let i = 0; i < count; i++) {
        const start = cells[i];
        if (!grid[start] || seen[start] === mark) continue;
        let top = 0, n = 0;
        stack[top++] = start;
        seen[start] = mark;
        while (top) {
          const p = stack[--top];
          cellR[n] = (p / STRIDE) | 0;
          cellC[n++] = p % STRIDE;
          let q = p + 1;
          if (grid[q] && seen[q] !== mark) { seen[q] = mark; stack[top++] = q; }
          q = p - 1;
          if (grid[q] && seen[q] !== mark) { seen[q] = mark; stack[top++] = q; }
          q = p + STRIDE;
          if (grid[q] && seen[q] !== mark) { seen[q] = mark; stack[top++] = q; }
          q = p - STRIDE;
          if (grid[q] && seen[q] !== mark) { seen[q] = mark; stack[top++] = q; }
        }
        if (n > 1) out.push(internShape(n));
      }
    }

    function normalise(list) {
      const n = list.length;
      for (let i = 1; i < n; i++) {
        const v = list[i];
        let j = i - 1;
        while (j >= 0 && list[j] > v) { list[j + 1] = list[j]; j--; }
        list[j + 1] = v;
      }
      let changed = false;
      for (let i = 0; i < n && list[i] < 2 * FIRST_SHAPE; i++) {
        if (list[i] === 0 || list[i] & 1) continue;
        const mate = list[i] + 1;
        for (let j = i + 1; j < n && list[j] <= mate; j++) {
          if (list[j] === mate) { list[i] = 0; list[j] = 0; changed = true; break; }
        }
      }
      if (changed) {
        let k = 0;
        for (let i = 0; i < n; i++) if (list[i]) list[k++] = list[i];
        list.length = k;
      }
      return list;
    }

    const grid = new Uint8Array(STRIDE * STRIDE);
    const gridCells = new Int32Array(MAX_CELLS);

    function flip(code) {
      return code >= 2 * FIRST_SHAPE && selfT[code >> 1] ? code : code ^ 1;
    }

    function makeKids(code) {
      const id = code >> 1;
      const out = [];
      if (id < FIRST_SHAPE) {
        if (code & 1) for (let j = 0; j < id; j++) out.push(j ? [j * 2] : []);
        return out;
      }
      const k = id * 4;
      const h = shapeKeys[k + 3] >> 7, w = shapeKeys[k + 3] & 127;
      let n = 0;
      for (let b = 0; b < h * w; b++) {
        if ((shapeKeys[k + (b >> 5)] >>> (b & 31)) & 1) {
          const p = (((b / w) | 0) + 1) * STRIDE + (b % w) + 1;
          grid[p] = 1;
          gridCells[n++] = p;
        }
      }
      const step = code & 1 ? 1 : STRIDE;
      const known = new Set();
      try {
        for (let i = 0; i < n; i++) {
          const from = gridCells[i];
          if (!grid[from + step]) continue;
          let end = from + step;
          while (grid[end]) {
            for (let q = from; q <= end; q += step) grid[q] = 0;
            const list = [];
            split(grid, gridCells, n, list);
            for (let q = from; q <= end; q += step) grid[q] = 1;
            if (!(code & 1)) for (let j = 0; j < list.length; j++) list[j] = flip(list[j]);
            normalise(list);
            const key = list.join();
            if (!known.has(key)) {
              known.add(key);
              out.push(list);
            }
            end += step;
          }
        }
      } finally {
        for (let i = 0; i < n; i++) grid[gridCells[i]] = 0;
      }
      return out;
    }

    function getKids(code) {
      if (kidStart[code]) return kidStart[code];
      const lists = makeKids(code);
      let need = 1;
      for (let i = 0; i < lists.length; i++) {
        const l = lists[i];
        need += 1 + l.length;
        for (let j = 0; j < l.length; j++) if (!exact[l[j] >> 1]) refine(l[j] >> 1);
      }
      if (poolUsed + need > pool.length) {
        if (pool.length < MAX_KID_INTS) {
          const next = new Int32Array(pool.length * 2);
          next.set(pool);
          pool = next;
        } else {
          kidStart.fill(0);
          poolUsed = 1;
        }
      }
      const start = poolUsed;
      pool[poolUsed++] = lists.length;
      for (let i = 0; i < lists.length; i++) {
        const l = lists[i];
        pool[poolUsed++] = l.length;
        for (let j = 0; j < l.length; j++) pool[poolUsed++] = l[j];
      }
      kidStart[code] = start;
      return start;
    }

    function tighten(code) {
      let b = -100;
      let at = getKids(code);
      let count = pool[at++];
      if (count) {
        let least = 100;
        while (count--) {
          let sum = 0;
          for (let n = pool[at++]; n > 0; n--) sum += bound[pool[at++] ^ 1];
          if (sum < least) least = sum;
        }
        b = least + 1;
      }
      at = getKids(code ^ 1);
      count = pool[at++];
      if (!count && b < 0) b = 0;
      while (count--) {
        let sum = -1;
        for (let n = pool[at++]; n > 0; n--) sum += bound[pool[at++]];
        if (sum > b) b = sum;
      }
      return b;
    }

    function refine(id) {
      exact[id] = 1;
      const a = tighten(id * 2), b = tighten(id * 2 + 1);
      if (a < bound[id * 2]) bound[id * 2] = a;
      if (b < bound[id * 2 + 1]) bound[id * 2 + 1] = b;
    }

    function hashList(list) {
      let h = list.length;
      for (let i = 0; i < list.length; i++) {
        h = Math.imul(h ^ list[i], 0x9e3779b1);
        h ^= h >>> 15;
      }
      h = Math.imul(h, 0x85ebca6b);
      return h ^ (h >>> 13);
    }

    function lookup(list) {
      const n = list.length;
      if (n > MAX_CODES) {
        const v = longTable.get(list.join());
        return v === undefined ? 0 : v;
      }
      const mask = (1 << tableBits) - 1;
      const h = hashList(list) & mask;
      for (let p = 0; p < 4; p++) {
        const b = ((h ^ p) & mask) * RECORD;
        const head = table[b];
        if (!head) return 0;
        if (head >> 2 !== n) continue;
        let i = 0;
        while (i < n && table[b + 1 + i] === list[i]) i++;
        if (i === n) return head & 3;
      }
      return 0;
    }

    function place(target, bits, list, value) {
      const n = list.length;
      const mask = (1 << bits) - 1;
      const h = hashList(list) & mask;
      let b = -1, fresh = 0;
      for (let p = 0; p < 4; p++) {
        const at = ((h ^ p) & mask) * RECORD;
        if (!target[at]) { b = at; fresh = 1; break; }
      }
      if (b < 0) b = ((h ^ (stats.nodes & 3)) & mask) * RECORD;
      target[b] = (n << 2) | value;
      for (let i = 0; i < n; i++) target[b + 1 + i] = list[i];
      return fresh;
    }

    function store(list, value) {
      if (list.length > MAX_CODES) {
        if (longTable.size > 100000) longTable.clear();
        longTable.set(list.join(), value);
        return;
      }
      if (tableUsed > 0.6 * (1 << tableBits) && tableBits < MAX_TABLE_BITS) {
        const bits = tableBits + 1;
        const next = new Int32Array(RECORD << bits);
        tableUsed = 0;
        const item = [];
        for (let b = 0; b < table.length; b += RECORD) {
          const head = table[b];
          if (!head) continue;
          item.length = head >> 2;
          for (let i = 0; i < item.length; i++) item[i] = table[b + 1 + i];
          tableUsed += place(next, bits, item, head & 3);
        }
        table = next;
        tableBits = bits;
      }
      tableUsed += place(table, tableBits, list, value);
    }

    let order = 0;

    function quick(list) {
      let me = 0, op = 0, cells = 0, runs = 0;
      for (let i = 0; i < list.length; i++) {
        const c = list[i];
        me += bound[c];
        op += bound[c ^ 1];
        cells += sizes[c >> 1];
        runs += runCount[c] - runCount[c ^ 1];
      }
      if (me <= 0) return 1;
      if (op < 0) return 2;
      order = me - op - 2 * cells + 2 * list.length - runs;
      return 0;
    }

    function search(list) {
      stats.nodes++;
      const n = list.length;
      const rest = [];
      const lists = [], scores = [];
      for (let i = 0; i < n; i++) {
        const code = list[i];
        if (i && list[i - 1] === code) continue;
        let at = getKids(code);
        let left = pool[at++];
        if (!left) continue;
        rest.length = 0;
        for (let j = 0; j < n; j++) if (j !== i) rest.push(flip(list[j]));
        while (left--) {
          const child = rest.slice();
          for (let k = pool[at++]; k > 0; k--) child.push(pool[at++]);
          normalise(child);
          let v = quick(child);
          const score = order;
          if (!v) v = lookup(child);
          if (v === 2) {
            store(list, 1);
            return 1;
          }
          if (v === 1) continue;
          lists.push(child);
          scores.push(score);
        }
      }
      const count = lists.length;
      for (let i = 0; i < count; i++) {
        let b = i;
        for (let j = i + 1; j < count; j++) if (scores[j] > scores[b]) b = j;
        const child = lists[b];
        lists[b] = lists[i];
        scores[b] = scores[i];
        const v = lookup(child) || search(child);
        if (v === 2) {
          store(list, 1);
          return 1;
        }
      }
      store(list, 2);
      return 2;
    }

    function value(list) {
      return (quick(list) || lookup(list) || search(list)) === 1;
    }

    function guarded(build) {
      try {
        return value(build());
      } catch (e) {
        if (e !== OVERFLOW) throw e;
        stats.resets++;
        reset();
        try {
          return value(build());
        } catch (again) {
          reset();
          if (again === OVERFLOW) throw new Error("Position too large for the memory limit");
          throw again;
        }
      }
    }

    function check(p) {
      const rows = p.rows, cols = p.cols;
      if (!Number.isInteger(rows) || !Number.isInteger(cols) || rows < 1 || cols < 1) throw new Error("Bad board size");
      if (rows * cols > MAX_CELLS) throw new Error("Board too large, limit is " + MAX_CELLS + " cells");
      if (!p.taken || p.taken.length !== rows * cols) throw new Error("taken must have rows*cols values");
      if (p.player !== "V" && p.player !== "H") throw new Error("player must be V or H");
    }

    const board = new Uint8Array(STRIDE * STRIDE);
    const boardCells = new Int32Array(MAX_CELLS);

    function boardList(rows, cols, taken, player) {
      let n = 0;
      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
          if (taken[r * cols + c]) continue;
          const p = (r + 1) * STRIDE + c + 1;
          board[p] = 1;
          boardCells[n++] = p;
        }
      }
      const list = [];
      try {
        split(board, boardCells, n, list);
      } finally {
        for (let i = 0; i < n; i++) board[boardCells[i]] = 0;
      }
      for (let i = 0; i < list.length; i++) {
        if (!exact[list[i] >> 1]) refine(list[i] >> 1);
        if (player === "H") list[i] = flip(list[i]);
      }
      return normalise(list);
    }

    function solve(p) {
      check(p);
      return guarded(() => boardList(p.rows, p.cols, p.taken, p.player));
    }

    function analyse(p, onMove) {
      check(p);
      const rows = p.rows, cols = p.cols;
      const taken = Array.from(p.taken, (x) => (x ? 1 : 0));
      const vertical = p.player === "V";
      const step = vertical ? cols : 1;
      const other = p.player === "V" ? "H" : "V";
      const moves = [];
      let wins = false;
      for (let from = 0; from < rows * cols; from++) {
        if (taken[from]) continue;
        const last = vertical ? (rows - 1) * cols + (from % cols) : (((from / cols) | 0) + 1) * cols - 1;
        for (let to = from + step; to <= last && !taken[to]; to += step) {
          const next = taken.slice();
          for (let q = from; q <= to; q += step) next[q] = 1;
          const move = { from, to, wins: !guarded(() => boardList(rows, cols, next, other)) };
          if (move.wins) wins = true;
          moves.push(move);
          if (onMove) onMove(move);
        }
      }
      return { wins: wins || moves.length === 0, moves };
    }

    reset();
    return {
      solve,
      analyse,
      clear: reset,
      stats: () => ({
        nodes: stats.nodes,
        resets: stats.resets,
        shapes: shapeCount - FIRST_SHAPE,
        positions: tableUsed,
        tableBytes: table.byteLength + shapeKeys.byteLength + shapeSlots.byteLength + bound.byteLength + exact.byteLength + selfT.byteLength + kidStart.byteLength + pool.byteLength
      })
    };
  }

  return { create };
});

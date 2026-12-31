"use strict";
importScripts("solver_tabuleiro.js");

const solver = SmallSolver.create();

self.onmessage = function (event) {
  const data = event.data || {};
  const id = data.id;
  try {
    const result = solver.analyse(
      { rows: data.rows, cols: data.cols, taken: data.taken, player: data.player },
      function (move) {
        self.postMessage({ id: id, type: "move", move: move });
      }
    );
    self.postMessage({ id: id, type: "done", wins: result.wins, moves: result.moves });
  } catch (error) {
    self.postMessage({ id: id, type: "error", message: String((error && error.message) || error) });
  }
};

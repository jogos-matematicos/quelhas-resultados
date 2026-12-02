(function (raiz) {
  function chave(J, A, n) {
    return J.join(",") + "|" + A.join(",") + "|" + n;
  }

  function inserir(lista, x) {
    var r = lista.slice();
    r.push(x);
    r.sort(function (a, b) {
      return a - b;
    });
    return r;
  }

  function tirar(lista, i) {
    var r = lista.slice();
    r.splice(i, 1);
    return r;
  }

  function Calculadora() {
    this.memo = new Map();
    this.nos = 0;
  }

  Calculadora.prototype.jogadas = function (J, n) {
    var out = [];
    for (var i = 0; i < J.length; i++) {
      if (i > 0 && J[i - 1] === J[i]) continue;
      var r = J[i];
      out.push({ tipo: "fechar", pilha: r, J: tirar(J, i), n: n });
      if (r >= 2) {
        var J2 = tirar(J, i);
        J2 = inserir(J2, r - 1);
        out.push({ tipo: "encurtar", pilha: r, J: J2, n: n });
      }
    }
    if (n > 0) {
      out.push({ tipo: "quadrado", pilha: 0, J: inserir(J, 1), n: n - 1 });
    }
    return out;
  };

  Calculadora.prototype.vence = function (J, A, n) {
    var k = chave(J, A, n);
    var c = this.memo.get(k);
    if (c !== undefined) return c;
    this.nos++;
    var ms = this.jogadas(J, n);
    var res = false;
    if (ms.length === 0) {
      res = true;
    } else {
      for (var i = 0; i < ms.length; i++) {
        if (!this.vence(A, ms[i].J, ms[i].n)) {
          res = true;
          break;
        }
      }
    }
    this.memo.set(k, res);
    return res;
  };

  Calculadora.prototype.analisar = function (J, A, n) {
    var Js = J.slice().sort(function (a, b) {
      return a - b;
    });
    var As = A.slice().sort(function (a, b) {
      return a - b;
    });
    var ganha = this.vence(Js, As, n);
    var ms = this.jogadas(Js, n);
    var boas = [];
    var todas = [];
    for (var i = 0; i < ms.length; i++) {
      var m = ms[i];
      var ok = !this.vence(As, m.J, m.n);
      todas.push({ tipo: m.tipo, pilha: m.pilha, vence: ok });
      if (ok) boas.push({ tipo: m.tipo, pilha: m.pilha });
    }
    return { ganha: ganha, jogadas: todas, vencedoras: boas, nos: this.nos };
  };

  var api = {
    Calculadora: Calculadora,
    metade: function (L) {
      return Math.floor(L / 2);
    },
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else raiz.Finais = api;
})(typeof window !== "undefined" ? window : this);

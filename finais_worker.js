importScripts("finais.js");
onmessage = function (e) {
  var d = e.data;
  var c = new self.Finais.Calculadora();
  var r = c.analisar(d.J, d.A, d.n);
  postMessage(r);
};

/** Benchmarks do laboratório. Roda no Web Worker (ou na thread principal como reserva). */
import {
  criarFuncao, bissecao, simpson, resolverGauss, lagrange, newtonDiferencasDivididas, compilar, avaliar, nosChebyshev,
} from '../numerilab/index.js';

function mediana(v) { const o = [...v].sort((a, b) => a - b); const m = o.length >> 1; return o.length % 2 ? o[m] : (o[m - 1] + o[m]) / 2; }

export const CASOS = [
  { id: 'avaliar', nome: 'Avaliar sin(x)^2 + cos(x)^2 + x/3 em 100 000 pontos (árvore pré-compilada)', fn: () => {
    const ast = compilar('sin(x)^2 + cos(x)^2 + x/3'); let s = 0; for (let i = 0; i < 100000; i += 1) s += avaliar(ast, { x: i / 1000 }); return s;
  } },
  { id: 'bissecao', nome: 'Bisseção em x^3 - x - 2, tolerância 1e-14 (1000 execuções)', fn: () => { const f = criarFuncao('x^3-x-2'); let r; for (let i = 0; i < 1000; i += 1) r = bissecao(f, 1, 2, 1e-14); return r.raiz; } },
  { id: 'simpson', nome: 'Simpson de sin(x) em [0, π] com n = 20 000 (inclui a estimativa com 2n)', fn: () => simpson(criarFuncao('sin(x)'), 0, Math.PI, 20000).valor },
  { id: 'gauss', nome: 'Eliminação de Gauss 30×30 (matriz dominante, semente fixa)', fn: () => {
    let s = 12345; const rnd = () => { s = (s * 1664525 + 1013904223) % 4294967296; return s / 4294967296 - 0.5; };
    const n = 30; const A = Array.from({ length: n }, (_, i) => Array.from({ length: n }, (__, j) => (i === j ? n : rnd()))); const b = Array.from({ length: n }, rnd);
    return resolverGauss(A, b).residuo_inf;
  } },
  { id: 'interp', nome: 'Lagrange e Newton, 40 nós de Chebyshev, 2 000 avaliações cada', fn: () => {
    const xs = nosChebyshev(-1, 1, 40); const ys = xs.map((x) => 1 / (1 + 25 * x * x)); let s = 0;
    for (let i = 0; i < 2000; i += 1) { const x = -0.99 + i * 0.00099; s += lagrange(xs, ys, x).valor + newtonDiferencasDivididas(xs, ys, x).valor; } return s;
  } },
];

export function executarBench(repeticoes = 15, aoProgredir = () => {}) {
  const agora = () => performance.now();
  const resultados = [];
  CASOS.forEach((c, k) => {
    c.fn(); c.fn(); // aquecimento (compilação JIT): 2 execuções descartadas
    const t = [];
    for (let r = 0; r < repeticoes; r += 1) { const t0 = agora(); c.fn(); t.push(agora() - t0); }
    resultados.push({ id: c.id, nome: c.nome, mediana: mediana(t), min: Math.min(...t), max: Math.max(...t), repeticoes, amostras: t });
    aoProgredir((k + 1) / CASOS.length);
  });
  return resultados;
}

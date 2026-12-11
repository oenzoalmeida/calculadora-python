/** Interpolação polinomial: Lagrange e Newton (diferenças divididas). Espelha numerilab/interpolacao.py. */
import { ErroNumerilab } from './errors.js';
import { LIMITE_PONTOS, exigirFinito } from './util.js';

function validar(xs, ys) {
  if (!Array.isArray(xs) || !Array.isArray(ys) || xs.length !== ys.length) {
    throw new ErroNumerilab('dimensao-invalida', 'xs e ys precisam ter o mesmo tamanho.');
  }
  const n = xs.length;
  if (n < 2) throw new ErroNumerilab('dimensao-invalida', 'A interpolação precisa de pelo menos 2 pontos.');
  if (n > LIMITE_PONTOS) throw new ErroNumerilab('limite-excedido', `O número de pontos não pode passar de ${LIMITE_PONTOS}.`);
  const X = xs.map((v) => exigirFinito(v, 'x'));
  const Y = ys.map((v) => exigirFinito(v, 'y'));
  for (let i = 0; i < n; i += 1) {
    for (let j = i + 1; j < n; j += 1) {
      if (X[i] === X[j]) {
        throw new ErroNumerilab('pontos-repetidos', `Os nós x[${i}] e x[${j}] são iguais (${X[i]}).`, { i, j });
      }
    }
  }
  return [X, Y];
}

function avisosDe(xs, x) {
  const avisos = [];
  const o = [...xs].sort((p, q) => p - q);
  const amplitude = o[o.length - 1] - o[0];
  let menor = Infinity;
  for (let i = 0; i + 1 < o.length; i += 1) menor = Math.min(menor, o[i + 1] - o[i]);
  if (menor < 1e-12 * Math.max(1, amplitude)) avisos.push('nos-quase-repetidos');
  if (x < o[0] || x > o[o.length - 1]) avisos.push('extrapolacao');
  if (xs.length >= 20) avisos.push('grau-alto');
  return avisos;
}

export function lagrange(xs, ys, x) {
  const [X, Y] = validar(xs, ys);
  x = exigirFinito(x, 'x');
  const n = X.length;
  let total = 0; let operacoes = 0;
  for (let i = 0; i < n; i += 1) {
    let termo = Y[i];
    for (let j = 0; j < n; j += 1) {
      if (j !== i) { termo = termo * (x - X[j]) / (X[i] - X[j]); operacoes += 4; }
    }
    total += termo; operacoes += 1;
  }
  if (!Number.isFinite(total)) throw new ErroNumerilab('nao-finito', 'A interpolação produziu um valor não finito.');
  return { valor: total, operacoes, avisos: avisosDe(X, x) };
}

export function newtonDiferencasDivididas(xs, ys, x) {
  const [X, Y] = validar(xs, ys);
  x = exigirFinito(x, 'x');
  const n = X.length;
  const coef = [...Y];
  let operacoes = 0;
  for (let j = 1; j < n; j += 1) {
    for (let i = n - 1; i >= j; i -= 1) { coef[i] = (coef[i] - coef[i - 1]) / (X[i] - X[i - j]); operacoes += 3; }
  }
  let valor = coef[n - 1];
  for (let i = n - 2; i >= 0; i -= 1) { valor = valor * (x - X[i]) + coef[i]; operacoes += 3; }
  if (!Number.isFinite(valor) || !coef.every(Number.isFinite)) throw new ErroNumerilab('nao-finito', 'A interpolação produziu um valor não finito.');
  return { valor, coeficientes: coef, operacoes, avisos: avisosDe(X, x) };
}

function validarNos(a, b, n) {
  a = exigirFinito(a, 'a'); b = exigirFinito(b, 'b');
  if (!(a < b) || !Number.isInteger(n) || n < 2 || n > LIMITE_PONTOS) {
    throw new ErroNumerilab('parametro-invalido', `Use a < b e 2 <= n <= ${LIMITE_PONTOS}.`);
  }
  return [a, b];
}

export function nosIgualmenteEspacados(a, b, n) {
  [a, b] = validarNos(a, b, n);
  return Array.from({ length: n }, (_, i) => a + (b - a) * i / (n - 1));
}

export function nosChebyshev(a, b, n) {
  [a, b] = validarNos(a, b, n);
  const meio = (a + b) / 2; const meia = (b - a) / 2;
  return Array.from({ length: n }, (_, k) => meio - meia * Math.cos((2 * k + 1) * Math.PI / (2 * n)));
}

/** Operações básicas com matrizes e vetores. Espelha numerilab/matrizes.py. */
import { ErroNumerilab } from './errors.js';
import { LIMITE_DIMENSAO, SomaCompensada, exigirFinito } from './util.js';

export function comoMatriz(A, nome = 'A') {
  if (!Array.isArray(A) || A.length === 0 || !A.every(Array.isArray)) {
    throw new ErroNumerilab('dimensao-invalida', `A matriz ${nome} precisa ser uma lista de linhas.`);
  }
  const n = A[0].length;
  if (n === 0 || A.some((l) => l.length !== n)) {
    throw new ErroNumerilab('dimensao-invalida', `Todas as linhas da matriz ${nome} precisam ter o mesmo tamanho.`);
  }
  if (A.length > LIMITE_DIMENSAO || n > LIMITE_DIMENSAO) {
    throw new ErroNumerilab('limite-excedido', `A dimensão não pode passar de ${LIMITE_DIMENSAO}.`);
  }
  return A.map((l) => l.map((v) => exigirFinito(v, nome)));
}

export function comoVetor(v, nome = 'v') {
  if (!Array.isArray(v) || v.length === 0) {
    throw new ErroNumerilab('dimensao-invalida', `O vetor ${nome} precisa ser uma lista não vazia.`);
  }
  if (v.length > LIMITE_DIMENSAO) throw new ErroNumerilab('limite-excedido', `O vetor não pode passar de ${LIMITE_DIMENSAO} elementos.`);
  return v.map((x) => exigirFinito(x, nome));
}

function mesmaForma(A, B) {
  if (A.length !== B.length || A[0].length !== B[0].length) {
    throw new ErroNumerilab('dimensao-invalida', 'As matrizes precisam ter o mesmo número de linhas e colunas.');
  }
}

export const somarMatrizes = (A, B) => {
  A = comoMatriz(A, 'A'); B = comoMatriz(B, 'B'); mesmaForma(A, B);
  return A.map((la, i) => la.map((a, j) => a + B[i][j]));
};

export const subtrairMatrizes = (A, B) => {
  A = comoMatriz(A, 'A'); B = comoMatriz(B, 'B'); mesmaForma(A, B);
  return A.map((la, i) => la.map((a, j) => a - B[i][j]));
};

export const multiplicarEscalar = (A, c) => {
  A = comoMatriz(A, 'A'); c = exigirFinito(c, 'c');
  return A.map((l) => l.map((a) => c * a));
};

export const transposta = (A) => {
  A = comoMatriz(A, 'A');
  return A[0].map((_, j) => A.map((l) => l[j]));
};

export function multiplicarMatrizes(A, B) {
  A = comoMatriz(A, 'A'); B = comoMatriz(B, 'B');
  if (A[0].length !== B.length) {
    throw new ErroNumerilab('dimensao-invalida',
      `O número de colunas de A (${A[0].length}) precisa igualar o de linhas de B (${B.length}).`);
  }
  const Bt = transposta(B);
  return A.map((la) => Bt.map((lb) => {
    const s = new SomaCompensada();
    for (let k = 0; k < la.length; k += 1) s.somar(la[k] * lb[k]);
    const v = s.total();
    if (!Number.isFinite(v)) throw new ErroNumerilab('nao-finito', 'A multiplicação produziu um valor não finito.');
    return v;
  }));
}

export function matrizVetor(A, v) {
  A = comoMatriz(A, 'A'); v = comoVetor(v);
  if (A[0].length !== v.length) {
    throw new ErroNumerilab('dimensao-invalida', `A matriz tem ${A[0].length} colunas e o vetor tem ${v.length} elementos.`);
  }
  return A.map((l) => {
    const s = new SomaCompensada();
    for (let k = 0; k < l.length; k += 1) s.somar(l[k] * v[k]);
    const t = s.total();
    if (!Number.isFinite(t)) throw new ErroNumerilab('nao-finito', 'O produto matriz-vetor produziu um valor não finito.');
    return t;
  });
}

export function produtoEscalar(u, v) {
  u = comoVetor(u, 'u'); v = comoVetor(v, 'v');
  if (u.length !== v.length) throw new ErroNumerilab('dimensao-invalida', 'Os vetores precisam ter o mesmo tamanho.');
  const s = new SomaCompensada();
  for (let k = 0; k < u.length; k += 1) s.somar(u[k] * v[k]);
  const r = s.total();
  if (!Number.isFinite(r)) throw new ErroNumerilab('nao-finito', 'O produto escalar produziu um valor não finito.');
  return r;
}

export function normaVetor(v, p = 2) {
  v = comoVetor(v);
  if (p === Infinity) return Math.max(...v.map(Math.abs));
  if (p !== 1 && p !== 2) throw new ErroNumerilab('parametro-invalido', 'As normas disponíveis são 1, 2 e infinito.');
  if (p === 1) return v.reduce((s, x) => s + Math.abs(x), 0);
  return Math.sqrt(produtoEscalar(v, v));
}

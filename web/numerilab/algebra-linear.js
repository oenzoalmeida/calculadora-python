/** Sistemas lineares: eliminação de Gauss com pivoteamento parcial e Gauss-Seidel. Espelha numerilab/algebra_linear.py. */
import { ErroNumerilab } from './errors.js';
import { LIMITE_DIMENSAO, exigirFinito, exigirMaxIter, exigirTolerancia } from './util.js';

const EPS = 2.220446049250313e-16;
const LIMIAR_MAL_CONDICIONADA = 1e8;
const LIMIAR_DIVERGENCIA = 1e100;

function validar(A, b, quadrada = false) {
  if (!Array.isArray(A) || A.length === 0 || !A.every(Array.isArray)) {
    throw new ErroNumerilab('dimensao-invalida', 'A matriz precisa ser uma lista de linhas.');
  }
  const m = A.length; const n = A[0].length;
  if (n === 0 || A.some((l) => l.length !== n)) {
    throw new ErroNumerilab('dimensao-invalida', 'Todas as linhas da matriz precisam ter o mesmo tamanho.');
  }
  if (m > LIMITE_DIMENSAO || n > LIMITE_DIMENSAO) {
    throw new ErroNumerilab('limite-excedido', `A dimensão não pode passar de ${LIMITE_DIMENSAO}.`);
  }
  if (!Array.isArray(b) || b.length !== m) {
    throw new ErroNumerilab('dimensao-invalida', `O vetor b precisa ter ${m} elemento(s).`);
  }
  const A2 = A.map((l) => l.map((v) => exigirFinito(v, 'A')));
  const b2 = b.map((v) => exigirFinito(v, 'b'));
  if (quadrada && m !== n) throw new ErroNumerilab('sistema-nao-quadrado', 'Este método exige matriz quadrada.');
  return [A2, b2, m, n];
}

export const normaInfVetor = (v) => v.reduce((m, x) => Math.max(m, Math.abs(x)), 0);
export function normaInfMatriz(A) {
  let m = 0;
  for (const linha of A) { let s = 0; for (const x of linha) s += Math.abs(x); m = Math.max(m, s); }
  return m;
}

function somaOrdenada(a, b) {
  let s = 0;
  for (let i = 0; i < a.length; i += 1) s += a[i] * b[i];
  return s;
}
const residuoDe = (A, x, b) => A.map((linha, i) => b[i] - somaOrdenada(linha, x));

function inversaNucleo(A, n) {
  const M = A.map((linha, i) => [...linha, ...Array.from({ length: n }, (_, j) => (i === j ? 1 : 0))]);
  for (let c = 0; c < n; c += 1) {
    let p = c;
    for (let i = c + 1; i < n; i += 1) if (Math.abs(M[i][c]) > Math.abs(M[p][c])) p = i;
    if (M[p][c] === 0) return null;
    [M[c], M[p]] = [M[p], M[c]];
    const piv = M[c][c];
    M[c] = M[c].map((v) => v / piv);
    for (let i = 0; i < n; i += 1) {
      if (i !== c && M[i][c] !== 0) {
        const f = M[i][c];
        M[i] = M[i].map((vi, j) => vi - f * M[c][j]);
      }
    }
  }
  return M.map((linha) => linha.slice(n));
}

export function resolverGauss(A, b, tol = null) {
  let m; let n;
  [A, b, m, n] = validar(A, b);
  let maxA = 0;
  for (const linha of A) for (const v of linha) maxA = Math.max(maxA, Math.abs(v));
  const maxB = normaInfVetor(b);
  if (tol === null) tol = Math.max(m, n) * EPS * maxA;
  else {
    tol = exigirFinito(tol, 'tolerância');
    if (tol < 0) throw new ErroNumerilab('parametro-invalido', 'A tolerância não pode ser negativa.');
  }
  const tolB = maxA === 0 ? Math.max(m, n) * EPS * maxB : (tol / maxA) * maxB;
  const M = A.map((linha, i) => [...linha, b[i]]);
  const etapas = []; const pivos = [];
  let trocas = 0; let r = 0;
  for (let c = 0; c < n; c += 1) {
    if (r === m) break;
    let p = r;
    for (let i = r + 1; i < m; i += 1) if (Math.abs(M[i][c]) > Math.abs(M[p][c])) p = i;
    if (Math.abs(M[p][c]) <= tol) continue;
    if (p !== r) { [M[r], M[p]] = [M[p], M[r]]; trocas += 1; }
    for (let i = r + 1; i < m; i += 1) {
      const fator = M[i][c] / M[r][c];
      if (fator !== 0) for (let j = c; j <= n; j += 1) M[i][j] = M[i][j] - fator * M[r][j];
      M[i][c] = 0;
    }
    pivos.push(c);
    etapas.push({ coluna: c, pivo: M[r][c], troca_com: p, matriz: M.map((l) => [...l]) });
    r += 1;
  }
  const posto = r;
  const avisos = [];
  if (M.some((l) => l.some((v) => !Number.isFinite(v)))) throw new ErroNumerilab('nao-finito', 'A eliminação produziu um valor não finito.');
  let inconsistente = false;
  for (let i = posto; i < m; i += 1) if (Math.abs(M[i][n]) > tolB) inconsistente = true;
  const res = {
    posto, tolerancia: tol, etapas, avisos, solucao: null, residuo_inf: null, residuo_relativo: null,
    condicao_inf: null, determinante: null, graus_de_liberdade: n - posto,
  };
  if (m === n) {
    let det = posto < n ? 0 : (trocas % 2 ? -1 : 1);
    if (posto === n) for (let k = 0; k < n; k += 1) det *= M[k][k];
    res.determinante = det;
  }
  if (inconsistente) { res.classificacao = 'incompativel'; return res; }
  const x = new Array(n).fill(0);
  for (let k = posto - 1; k >= 0; k -= 1) {
    const c = pivos[k];
    let s = M[k][n];
    for (let j = c + 1; j < n; j += 1) s = s - M[k][j] * x[j];
    x[c] = s / M[k][c];
  }
  if (!x.every(Number.isFinite)) throw new ErroNumerilab('nao-finito', 'A substituição produziu uma solução não finita.');
  res.solucao = x;
  res.classificacao = posto === n ? 'determinado' : 'indeterminado';
  const rinf = normaInfVetor(residuoDe(A, x, b));
  res.residuo_inf = rinf;
  const den = normaInfMatriz(A) * normaInfVetor(x) + maxB;
  res.residuo_relativo = den > 0 ? rinf / den : 0;
  if (res.classificacao === 'indeterminado') avisos.push('infinitas-solucoes-variaveis-livres-zero');
  if (m === n && posto === n) {
    const inv = inversaNucleo(A, n);
    if (inv === null) avisos.push('condicao-nao-calculada');
    else {
      const cond = normaInfMatriz(A) * normaInfMatriz(inv);
      res.condicao_inf = cond;
      if (cond >= 1 / EPS) avisos.push('singular-numericamente');
      else if (cond > LIMIAR_MAL_CONDICIONADA) avisos.push('mal-condicionada');
    }
  }
  let proxima = posto < Math.min(m, n);
  if (!proxima && m === n && posto === n && tol > 0) {
    for (let k = 0; k < n; k += 1) if (Math.abs(M[k][k]) <= 1e3 * tol) proxima = true;
  }
  if (proxima) avisos.push('decisao-de-posto-depende-da-tolerancia');
  return res;
}

export function diagonalDominante(A) {
  const n = A.length;
  return A.every((linha, i) => {
    let s = 0;
    for (let j = 0; j < n; j += 1) if (j !== i) s += Math.abs(linha[j]);
    return Math.abs(linha[i]) > s;
  });
}

export function gaussSeidel(A, b, x0 = null, tol = 1e-10, maxIter = 500) {
  let n;
  [A, b, , n] = validar(A, b, true);
  tol = exigirTolerancia(tol); maxIter = exigirMaxIter(maxIter);
  for (let i = 0; i < n; i += 1) {
    if (A[i][i] === 0) {
      throw new ErroNumerilab('diagonal-nula', `O elemento a[${i + 1}][${i + 1}] da diagonal é zero; reordene as equações.`, { i });
    }
  }
  let x;
  if (x0 === null) x = new Array(n).fill(0);
  else {
    if (x0.length !== n) throw new ErroNumerilab('dimensao-invalida', `x0 precisa ter ${n} elementos.`);
    x = x0.map((v) => exigirFinito(v, 'x0'));
  }
  const avisos = [];
  const dominante = diagonalDominante(A);
  if (!dominante) avisos.push('sem-dominancia-diagonal-convergencia-nao-garantida');
  const linhas = [];
  let motivo = 'max-iter'; let convergiu = false;
  const maxB = normaInfVetor(b);
  for (let k = 1; k <= maxIter; k += 1) {
    let dif = 0;
    for (let i = 0; i < n; i += 1) {
      let s = b[i];
      for (let j = 0; j < n; j += 1) if (j !== i) s = s - A[i][j] * x[j];
      const novo = s / A[i][i];
      dif = Math.max(dif, Math.abs(novo - x[i]));
      x[i] = novo;
    }
    if (!x.every(Number.isFinite) || normaInfVetor(x) > LIMIAR_DIVERGENCIA) {
      throw new ErroNumerilab('divergencia', 'As iterações de Gauss-Seidel divergiram.', { k });
    }
    linhas.push({ k, x: [...x], erro: dif, residuo: normaInfVetor(residuoDe(A, x, b)) });
    if (dif <= tol * Math.max(1, normaInfVetor(x))) { motivo = 'tolerancia-passo'; convergiu = true; break; }
  }
  if (!convergiu) avisos.push('limite-de-iteracoes');
  const rinf = normaInfVetor(residuoDe(A, x, b));
  const den = normaInfMatriz(A) * normaInfVetor(x) + maxB;
  if (convergiu && rinf > Math.sqrt(tol) * Math.max(1, maxB)) avisos.push('passo-pequeno-residuo-grande');
  return {
    solucao: x, iteracoes: linhas, n_iteracoes: linhas.length, convergiu, motivo,
    diagonal_dominante: dominante, residuo_inf: rinf, residuo_relativo: den > 0 ? rinf / den : 0, avisos,
  };
}

export function determinante(A) {
  // Determinante por eliminação com pivoteamento parcial. O(n³).
  let [M] = validar(A, new Array(A && A.length || 0).fill(0), true);
  M = M.map((l) => [...l]);
  const n = M.length;
  const maxA = Math.max(...M.flat().map(Math.abs));
  const tol = n * EPS * maxA;
  let det = 1; let trocas = 0; let r = 0;
  for (let c = 0; c < n; c += 1) {
    if (r === n) break;
    let p = r;
    for (let i = r + 1; i < n; i += 1) if (Math.abs(M[i][c]) > Math.abs(M[p][c])) p = i;
    if (Math.abs(M[p][c]) <= tol) continue;
    if (p !== r) { [M[r], M[p]] = [M[p], M[r]]; trocas += 1; }
    det *= M[r][c];
    for (let i = r + 1; i < n; i += 1) {
      const fator = M[i][c] / M[r][c];
      if (fator !== 0) for (let j = c; j < n; j += 1) M[i][j] -= fator * M[r][j];
    }
    r += 1;
  }
  if (r < n) return 0;
  if (trocas % 2) det = -det;
  if (!Number.isFinite(det)) throw new ErroNumerilab('nao-finito', 'O determinante não cabe em ponto flutuante.');
  return det;
}

export function inversa(A) {
  // Inversa por Gauss-Jordan com pivoteamento parcial, com diagnósticos.
  const [M] = validar(A, new Array(A && A.length || 0).fill(0), true);
  const n = M.length;
  const inv = inversaNucleo(M, n);
  if (inv === null) {
    throw new ErroNumerilab('singular', 'A matriz é singular dentro da tolerância e não tem inversa.');
  }
  let residuo = 0;
  for (let i = 0; i < n; i += 1) {
    for (let j = 0; j < n; j += 1) {
      let s = 0;
      for (let k = 0; k < n; k += 1) s += M[i][k] * inv[k][j];
      residuo = Math.max(residuo, Math.abs(s - (i === j ? 1 : 0)));
    }
  }
  const cond = normaInfMatriz(M) * normaInfMatriz(inv);
  const avisos = [];
  if (cond >= 1 / EPS) avisos.push('singular-numericamente');
  else if (cond > LIMIAR_MAL_CONDICIONADA) avisos.push('mal-condicionada');
  if (residuo > 1e-8) avisos.push('residuo-da-inversa-alto');
  return { inversa: inv, residuo_inf: residuo, condicao_inf: cond, determinante: determinante(M), avisos };
}

export function gaussJordan(A, b, tol = null) {
  // Resolve A x = b reduzindo [A|b] à forma escalonada reduzida (RREF).
  const [A2, b2, m, n] = validar(A, b);
  A = A2; b = b2;
  const maxA = Math.max(...A.flat().map(Math.abs));
  const maxB = normaInfVetor(b);
  if (tol === null || tol === undefined) tol = Math.max(m, n) * EPS * maxA;
  else {
    tol = exigirFinito(tol, 'tolerância');
    if (tol < 0) throw new ErroNumerilab('parametro-invalido', 'A tolerância não pode ser negativa.');
  }
  const tolB = maxA === 0 ? Math.max(m, n) * EPS * maxB : (tol / maxA) * maxB;
  const M = A.map((linha, i) => [...linha, b[i]]);
  const pivos = [];
  const etapas = [];
  let r = 0;
  for (let c = 0; c < n; c += 1) {
    if (r === m) break;
    let p = r;
    for (let i = r + 1; i < m; i += 1) if (Math.abs(M[i][c]) > Math.abs(M[p][c])) p = i;
    if (Math.abs(M[p][c]) <= tol) continue;
    if (p !== r) [M[r], M[p]] = [M[p], M[r]];
    const pivo = M[r][c];
    M[r] = M[r].map((v) => v / pivo);
    for (let i = 0; i < m; i += 1) {
      if (i !== r && M[i][c] !== 0) {
        const fator = M[i][c];
        for (let j = c; j <= n; j += 1) M[i][j] -= fator * M[r][j];
      }
    }
    pivos.push(c);
    etapas.push({ coluna: c, pivo, troca_com: p, matriz: M.map((l) => [...l]) });
    r += 1;
  }
  const posto = r;
  const avisos = [];
  if (M.flat().some((v) => !Number.isFinite(v))) {
    throw new ErroNumerilab('nao-finito', 'A redução produziu um valor não finito.');
  }
  const resultado = {
    posto, tolerancia: tol, etapas, avisos,
    solucao: null, residuo_inf: null, residuo_relativo: null,
    graus_de_liberdade: n - posto,
  };
  const inconsistente = M.slice(posto).some((linha) => Math.abs(linha[n]) > tolB);
  if (inconsistente) { resultado.classificacao = 'incompativel'; return resultado; }
  const x = new Array(n).fill(0);
  pivos.forEach((c, k) => { x[c] = M[k][n]; });
  if (x.some((v) => !Number.isFinite(v))) {
    throw new ErroNumerilab('nao-finito', 'A redução produziu uma solução não finita.');
  }
  resultado.solucao = x;
  resultado.classificacao = posto === n ? 'determinado' : 'indeterminado';
  const rinf = normaInfVetor(residuoDe(A, x, b));
  resultado.residuo_inf = rinf;
  const den = normaInfMatriz(A) * normaInfVetor(x) + maxB;
  resultado.residuo_relativo = den > 0 ? rinf / den : 0;
  if (resultado.classificacao === 'indeterminado') avisos.push('infinitas-solucoes-variaveis-livres-zero');
  if (posto < Math.min(m, n)) avisos.push('decisao-de-posto-depende-da-tolerancia');
  return resultado;
}

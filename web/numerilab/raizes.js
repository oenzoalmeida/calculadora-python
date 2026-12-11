/** Raízes de f(x) = 0: bisseção, Newton-Raphson e secante. Espelha numerilab/raizes.py.
 * Igualdade f(x) === 0 em ponto flutuante NÃO prova raiz matemática exata (pode ser
 * arredondamento ou subfluxo): o motivo é 'residuo-zero' e o erro estimado não é zerado.
 * `convergiu` só é true quando o critério de tolerância pedido foi demonstrado; encerramento
 * por resíduo nulo em float vem com convergiu false e o aviso 'residuo-zero-nao-e-convergencia',
 * e parada por precisão esgotada vem com motivo 'estagnacao' e o aviso 'estagnacao-precisao'. */
import { ErroNumerilab } from './errors.js';
import {
  H_DIFERENCA_CENTRAL, avaliarFuncao, exigirFinito, exigirMaxIter, exigirTolerancia,
} from './util.js';

const AVISO_RESIDUO_ZERO = 'residuo-zero-nao-e-convergencia';
const AVISO_ESTAGNACAO = 'estagnacao-precisao';
const LIMIAR_DIVERGENCIA = 1e100;

/** p ≈ ln(e3/e2) / ln(e2/e1) com os três últimos erros acima do piso; null se não der. */
export function ordemObservada(erros, piso = 1e-15) {
  const uteis = erros.filter((e) => e > piso && Number.isFinite(e));
  if (uteis.length < 3) return null;
  const [e1, e2, e3] = uteis.slice(-3);
  const d = Math.log(e2 / e1);
  if (d === 0) return null;
  const p = Math.log(e3 / e2) / d;
  return Number.isFinite(p) ? p : null;
}

function resultado(raiz, erroEst, f, linhas, convergiu, motivo, erros, avisos) {
  return {
    raiz, erro_estimado: erroEst, residuo: avaliarFuncao(f, raiz), iteracoes: linhas,
    n_iteracoes: linhas.length, convergiu, motivo, ordem_observada: ordemObservada(erros), avisos,
  };
}

const meio = (a, b) => (a < 0 && b > 0 ? a / 2 + b / 2 : a + (b - a) / 2);
const residuoAtende = (fx, escala, tol) => Math.abs(fx) >= 2 ** -1022 && escala > 0 && Math.abs(fx) / escala <= tol;

export function bissecao(f, a, b, tol = 1e-10, maxIter = 100) {
  a = exigirFinito(a, 'a'); b = exigirFinito(b, 'b');
  tol = exigirTolerancia(tol); maxIter = exigirMaxIter(maxIter);
  if (!(a < b)) throw new ErroNumerilab('intervalo-invalido', 'O intervalo precisa ter a < b.');
  let fa = avaliarFuncao(f, a);
  const fb = avaliarFuncao(f, b);
  const avisos = []; const linhas = []; const erros = [];
  if (tol < 2.220446049250313e-16 * Math.max(1, Math.abs(a), Math.abs(b))) avisos.push('tolerancia-abaixo-da-precisao');
  if (fa === 0 || fb === 0) { avisos.push(AVISO_RESIDUO_ZERO); return resultado(fa === 0 ? a : b, null, f, [], false, 'residuo-zero-no-extremo', [], avisos); }
  if ((fa > 0) === (fb > 0)) {
    throw new ErroNumerilab('sem-mudanca-de-sinal',
      'f(a) e f(b) têm o mesmo sinal: a bisseção não garante raiz no intervalo.', { fa, fb });
  }
  const limite = Math.max(Math.abs(fa), Math.abs(fb));
  let motivo = 'max-iter'; let convergiu = false;
  let c = a; let erroEst = (b - a) / 2;
  for (let k = 1; k <= maxIter; k += 1) {
    c = meio(a, b);
    erroEst = Math.max(c - a, b - c);
    if (c === a || c === b) {
      // a e b são vizinhos em ponto flutuante: o intervalo não diminui mais.
      const fc = avaliarFuncao(f, c);
      linhas.push({ k, a, b, x: c, fx: fc, erro: erroEst });
      erros.push(erroEst);
      if (erroEst < tol) { motivo = 'tolerancia-intervalo'; convergiu = true; } else { motivo = 'estagnacao'; avisos.push(AVISO_ESTAGNACAO); }
      break;
    }
    const fc = avaliarFuncao(f, c);
    linhas.push({ k, a, b, x: c, fx: fc, erro: erroEst });
    erros.push(erroEst);
    if (fc === 0) { motivo = 'residuo-zero'; avisos.push(AVISO_RESIDUO_ZERO); break; }
    if (erroEst < tol) { motivo = 'tolerancia-intervalo'; convergiu = true; break; }
    if ((fa > 0) === (fc > 0)) { a = c; fa = fc; } else { b = c; }
  }
  if (!convergiu && motivo === 'max-iter') avisos.push('limite-de-iteracoes');
  const res = resultado(c, erroEst, f, linhas, convergiu, motivo, erros, avisos);
  if (Math.abs(res.residuo) > limite) avisos.push('possivel-descontinuidade');
  return res;
}

function derivadaNumerica(f, x) {
  const h = H_DIFERENCA_CENTRAL * Math.max(1, Math.abs(x));
  return (avaliarFuncao(f, x + h) - avaliarFuncao(f, x - h)) / (2 * h);
}

export function newton(f, x0, df = null, tol = 1e-10, maxIter = 50) {
  let x = exigirFinito(x0, 'x0');
  tol = exigirTolerancia(tol); maxIter = exigirMaxIter(maxIter);
  const avisos = []; const linhas = []; const erros = [];
  const f0 = avaliarFuncao(f, x);
  if (df === null) avisos.push('derivada-numerica');
  let anterior2 = null;
  let motivo = 'max-iter'; let convergiu = false; let erroEst = Infinity;
  for (let k = 1; k <= maxIter; k += 1) {
    const fx = avaliarFuncao(f, x);
    if (fx === 0) {
      linhas.push({ k, x, fx, dfx: null, erro: null });
      motivo = 'residuo-zero'; avisos.push(AVISO_RESIDUO_ZERO);
      if (!Number.isFinite(erroEst)) erroEst = null;
      break;
    }
    const d = df !== null ? avaliarFuncao(df, x) : derivadaNumerica(f, x);
    if (d === 0) {
      throw new ErroNumerilab('derivada-nula',
        `A derivada calculada é nula em x = ${x}; o passo de Newton não está definido.`, { x, dfx: d });
    }
    const novo = x - fx / d;
    if (!Number.isFinite(novo) || Math.abs(novo) > LIMIAR_DIVERGENCIA) {
      throw new ErroNumerilab('divergencia', 'As iterações divergiram (|x| passou de 1e100).', { k });
    }
    const passo = Math.abs(novo - x);
    linhas.push({ k, x, fx, dfx: d, erro: passo });
    erros.push(passo);
    if (anterior2 !== null && novo === anterior2 && passo > 0) {
      motivo = 'ciclo'; erroEst = passo; x = novo; avisos.push('ciclo-detectado'); break;
    }
    anterior2 = x; x = novo;
    if (passo === 0) {
      // o ponto não se move mais em ponto flutuante.
      if (residuoAtende(fx, Math.abs(f0), tol)) { motivo = 'tolerancia-residuo'; convergiu = true; }
      else { motivo = 'estagnacao'; avisos.push(AVISO_ESTAGNACAO); }
      if (erroEst === Infinity) erroEst = null;
      break;
    }
    if (passo <= tol * Math.max(1, Math.abs(x)) && residuoAtende(avaliarFuncao(f, x), Math.abs(f0), Math.sqrt(tol))) { motivo = 'tolerancia-passo'; convergiu = true; erroEst = passo; break; }
    erroEst = passo;
  }
  if (!convergiu && motivo === 'max-iter') avisos.push('limite-de-iteracoes');
  const res = resultado(x, erroEst, f, linhas, convergiu, motivo, erros, avisos);
  if (convergiu && Math.abs(res.residuo) > Math.sqrt(tol) * Math.max(1, Math.abs(f0))) avisos.push('passo-pequeno-residuo-grande');
  if (convergiu && res.ordem_observada !== null && res.ordem_observada < 1.3 && linhas.length >= 5) {
    avisos.push('convergencia-linear-raiz-multipla-provavel');
  }
  return res;
}

export function secante(f, x0, x1, tol = 1e-10, maxIter = 50) {
  let a = exigirFinito(x0, 'x0'); let b = exigirFinito(x1, 'x1');
  tol = exigirTolerancia(tol); maxIter = exigirMaxIter(maxIter);
  if (a === b) throw new ErroNumerilab('parametro-invalido', 'x0 e x1 precisam ser diferentes.');
  let fa = avaliarFuncao(f, a); let fb = avaliarFuncao(f, b);
  const avisos = []; const linhas = []; const erros = [];
  const f0 = Math.max(Math.abs(fa), Math.abs(fb));
  let motivo = 'max-iter'; let convergiu = false; let erroEst = Infinity;
  let x = b;
  for (let k = 1; k <= maxIter; k += 1) {
    if (fb === 0) {
      linhas.push({ k, x: b, fx: fb, erro: null });
      x = b; motivo = 'residuo-zero'; avisos.push(AVISO_RESIDUO_ZERO);
      if (!Number.isFinite(erroEst)) erroEst = null;
      break;
    }
    const escala = Math.max(Math.abs(fa), Math.abs(fb));
    const den = fb / escala - fa / escala;
    if (den === 0) {
      throw new ErroNumerilab('secante-horizontal',
        'f(x_{k-1}) = f(x_k): a reta secante é horizontal e não corta o eixo.', { k });
    }
    const novo = b - ((fb / escala) / den) * (b - a);
    if (!Number.isFinite(novo) || Math.abs(novo) > LIMIAR_DIVERGENCIA) {
      throw new ErroNumerilab('divergencia', 'As iterações divergiram (|x| passou de 1e100).', { k });
    }
    const passo = Math.abs(novo - b);
    linhas.push({ k, x: b, fx: fb, erro: passo });
    erros.push(passo);
    a = b; fa = fb; b = novo; fb = avaliarFuncao(f, b);
    x = b;
    if (passo === 0) {
      if (residuoAtende(fb, f0, tol)) { motivo = 'tolerancia-residuo'; convergiu = true; }
      else { motivo = 'estagnacao'; avisos.push(AVISO_ESTAGNACAO); }
      if (erroEst === Infinity) erroEst = null;
      break;
    }
    erroEst = passo;
    if (passo <= tol * Math.max(1, Math.abs(b)) && residuoAtende(fb, f0, Math.sqrt(tol))) { motivo = 'tolerancia-passo'; convergiu = true; break; }
  }
  if (!convergiu && motivo === 'max-iter') avisos.push('limite-de-iteracoes');
  const res = resultado(x, erroEst, f, linhas, convergiu, motivo, erros, avisos);
  if (convergiu && Math.abs(res.residuo) > Math.sqrt(tol) * Math.max(1, f0)) avisos.push('passo-pequeno-residuo-grande');
  return res;
}

/** Falsa posição com ajuste de Illinois. Espelha numerilab/raizes.py (falsa_posicao). */
export function falsaPosicao(f, a, b, tol = 1e-10, maxIter = 100) {
  a = exigirFinito(a, 'a'); b = exigirFinito(b, 'b');
  tol = exigirTolerancia(tol); maxIter = exigirMaxIter(maxIter);
  if (!(a < b)) throw new ErroNumerilab('intervalo-invalido', 'O intervalo precisa ter a < b.');
  let fa = avaliarFuncao(f, a); let fb = avaliarFuncao(f, b);
  const avisos = []; const linhas = []; const erros = [];
  if (tol < 2.220446049250313e-16 * Math.max(1, Math.abs(a), Math.abs(b))) avisos.push('tolerancia-abaixo-da-precisao');
  if (fa === 0 || fb === 0) { avisos.push(AVISO_RESIDUO_ZERO); return resultado(fa === 0 ? a : b, null, f, [], false, 'residuo-zero-no-extremo', [], avisos); }
  if ((fa > 0) === (fb > 0)) {
    throw new ErroNumerilab('sem-mudanca-de-sinal',
      'f(a) e f(b) têm o mesmo sinal: a falsa posição não garante raiz no intervalo.', { fa, fb });
  }
  const limite = Math.max(Math.abs(fa), Math.abs(fb));
  let motivo = 'max-iter'; let convergiu = false;
  let c = a; let fc = fa; let erroEst = Infinity; let ultimoLado = 0;
  for (let k = 1; k <= maxIter; k += 1) {
    const escala = Math.max(Math.abs(fa), Math.abs(fb));
    const u = Math.abs(fa) / escala; const v = Math.abs(fb) / escala;
    c = a * (v / (u + v)) + b * (u / (u + v));
    if (!(a < c && c < b)) c = meio(a, b);
    erroEst = Math.max(c - a, b - c);
    if (c === a || c === b) {
      // os extremos são vizinhos em ponto flutuante: o intervalo não diminui mais.
      fc = avaliarFuncao(f, c);
      linhas.push({ k, a, b, x: c, fx: fc, erro: erroEst });
      erros.push(erroEst);
      if (erroEst < tol) { motivo = 'tolerancia-intervalo'; convergiu = true; }
      else { motivo = 'estagnacao'; avisos.push(AVISO_ESTAGNACAO); }
      break;
    }
    fc = avaliarFuncao(f, c);
    linhas.push({ k, a, b, x: c, fx: fc, erro: erroEst });
    erros.push(erroEst);
    if (fc === 0) { motivo = 'residuo-zero'; avisos.push(AVISO_RESIDUO_ZERO); break; }
    const lado = fc > 0 ? 1 : -1;
    if ((fa > 0) === (fc > 0)) {
      a = c; fa = fc;
      if (ultimoLado === lado) fb /= 2; else ultimoLado = lado;
    } else {
      b = c; fb = fc;
      if (ultimoLado === lado) fa /= 2; else ultimoLado = lado;
    }
    erroEst = Math.max(c - a, b - c);
    if (erroEst < tol || residuoAtende(fc, limite, tol)) {
      motivo = erroEst < tol ? 'tolerancia-intervalo' : 'tolerancia-residuo'; convergiu = true; break;
    }
  }
  if (!convergiu && motivo === 'max-iter') avisos.push('limite-de-iteracoes');
  const res = resultado(c, erroEst, f, linhas, convergiu, motivo, erros, avisos);
  if (Math.abs(res.residuo) > limite) avisos.push('possivel-descontinuidade');
  return res;
}

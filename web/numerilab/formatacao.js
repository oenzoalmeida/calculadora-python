/** Formatação e comparação numéricas; mesma regra de numerilab/formatacao.py. */
import { ErroNumerilab } from './errors.js';

export const EPS = 2.220446049250313e-16;

export function formatarNumero(x, digitos = 12, virgula = true) {
  if (typeof x !== 'number' || !Number.isFinite(x)) {
    throw new ErroNumerilab('nao-finito', 'O valor não é um número finito.');
  }
  if (x === 0) return '0';
  const sinal = x < 0 ? '-' : '';
  // toExponential arredonda o valor binário exato (metade para cima), como o Python.
  const [mant, exp] = Math.abs(x).toExponential(digitos - 1).split('e');
  const expoente = Number(exp);
  const digs = mant.replace('.', '');
  let texto;
  if (expoente >= -6 && expoente <= 14) {
    let inteira, frac;
    if (expoente >= 0) {
      inteira = digs.slice(0, expoente + 1).padEnd(expoente + 1, '0');
      frac = digs.slice(expoente + 1);
    } else {
      inteira = '0';
      frac = '0'.repeat(-expoente - 1) + digs;
    }
    frac = frac.replace(/0+$/, '');
    texto = inteira + (frac ? '.' + frac : '');
  } else {
    const frac = digs.slice(1).replace(/0+$/, '');
    texto = digs[0] + (frac ? '.' + frac : '') + 'e' + (expoente >= 0 ? '+' : '-') + Math.abs(expoente);
  }
  if (virgula) texto = texto.replace('.', ',');
  return sinal + texto;
}

const _buf = new DataView(new ArrayBuffer(8));
function ordemDosBits(x) {
  _buf.setFloat64(0, x);
  let i = _buf.getBigInt64(0);
  if (i < 0n) i = -(1n << 63n) - i;
  return i;
}

/** Distância em ULPs (Number; exata até 2^53). Infinity se algum valor não for finito. */
export function distanciaUlp(a, b) {
  if (!Number.isFinite(a) || !Number.isFinite(b)) return Infinity;
  const d = ordemDosBits(a) - ordemDosBits(b);
  return Number(d < 0n ? -d : d);
}

export function comparar(obtido, esperado, rtol = 1e-12, atol = 0, ulp = null) {
  if (!Number.isFinite(obtido) || !Number.isFinite(esperado)) return obtido === esperado;
  if (Math.abs(obtido - esperado) <= atol + rtol * Math.abs(esperado)) return true;
  return ulp !== null && distanciaUlp(obtido, esperado) <= ulp;
}

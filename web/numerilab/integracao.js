/** Integração composta: trapézios e Simpson. Espelha numerilab/integracao.py (hipóteses lá). */
import { ErroNumerilab } from './errors.js';
import { LIMITE_SUBINTERVALOS, SomaCompensada, avaliarFuncao, exigirFinito } from './util.js';

function validar(a, b, n, par) {
  a = exigirFinito(a, 'a'); b = exigirFinito(b, 'b');
  if (!(a < b)) throw new ErroNumerilab('intervalo-invalido', 'O intervalo precisa ter a < b.');
  if (!Number.isInteger(n) || n < 1) {
    throw new ErroNumerilab('parametro-invalido', 'O número de subintervalos precisa ser um inteiro positivo.');
  }
  if (par && n % 2 !== 0) throw new ErroNumerilab('parametro-invalido', 'Simpson exige número par de subintervalos.');
  if (n > LIMITE_SUBINTERVALOS) {
    throw new ErroNumerilab('limite-excedido', `O número de subintervalos não pode passar de ${LIMITE_SUBINTERVALOS}.`);
  }
  return [a, b];
}

function regraTrapezios(f, a, b, n) {
  const h = (b - a) / n;
  const s = new SomaCompensada();
  s.somar((avaliarFuncao(f, a) + avaliarFuncao(f, b)) / 2);
  for (let i = 1; i < n; i += 1) s.somar(avaliarFuncao(f, a + i * h));
  return h * s.total();
}

function regraSimpson(f, a, b, n) {
  const h = (b - a) / n;
  const s = new SomaCompensada();
  s.somar(avaliarFuncao(f, a));
  s.somar(avaliarFuncao(f, b));
  for (let i = 1; i < n; i += 1) s.somar((i % 2 === 1 ? 4 : 2) * avaliarFuncao(f, a + i * h));
  return h / 3 * s.total();
}

function executar(regra, ordem, divisor, f, a, b, n, par) {
  [a, b] = validar(a, b, n, par);
  const valor = regra(f, a, b, n);
  const avisos = [];
  let erro = null;
  if (2 * n <= LIMITE_SUBINTERVALOS) erro = Math.abs(regra(f, a, b, 2 * n) - valor) * divisor;
  else avisos.push('erro-nao-estimado-limite');
  if (!Number.isFinite(valor) || (erro !== null && !Number.isFinite(erro))) throw new ErroNumerilab('nao-finito', 'A quadratura produziu um valor não finito.');
  return { valor, n, h: (b - a) / n, ordem_teorica: ordem, erro_estimado: erro, avaliacoes: n + 1, avisos };
}

export const trapezios = (f, a, b, n = 100) => executar(regraTrapezios, 2, 4 / 3, f, a, b, n, false);
export const simpson = (f, a, b, n = 100) => executar(regraSimpson, 4, 16 / 15, f, a, b, n, true);

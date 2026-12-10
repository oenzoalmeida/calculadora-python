/** Auxiliares compartilhados pelos métodos numéricos (espelha numerilab/_util.py). */
import { ErroNumerilab } from './errors.js';

export const LIMITE_ITERACOES = 10000;
export const LIMITE_SUBINTERVALOS = 1000000;
export const LIMITE_PONTOS = 200;
export const LIMITE_DIMENSAO = 50;
export const H_DIFERENCA_CENTRAL = 6.0554544523933395e-06;

export function exigirFinito(valor, nome) {
  if (typeof valor !== 'number' || !Number.isFinite(valor)) {
    throw new ErroNumerilab('parametro-invalido', `O parâmetro '${nome}' precisa ser um número finito.`);
  }
  return valor;
}

export function exigirTolerancia(tol) {
  tol = exigirFinito(tol, 'tolerância');
  if (tol <= 0) throw new ErroNumerilab('parametro-invalido', 'A tolerância precisa ser positiva.');
  return tol;
}

export function exigirMaxIter(n) {
  if (!Number.isInteger(n) || n < 1) {
    throw new ErroNumerilab('parametro-invalido', 'O limite de iterações precisa ser um inteiro positivo.');
  }
  if (n > LIMITE_ITERACOES) {
    throw new ErroNumerilab('limite-excedido', `O limite de iterações não pode passar de ${LIMITE_ITERACOES}.`);
  }
  return n;
}

export function avaliarFuncao(f, x) {
  const y = f(x);
  if (typeof y !== 'number' || !Number.isFinite(y)) {
    throw new ErroNumerilab('nao-finito', `A função deu resultado não finito em x = ${x}.`, { x });
  }
  return y;
}

/** Soma de Neumaier: mesma ordem e operações do Python. */
export class SomaCompensada {
  constructor() { this.soma = 0; this.comp = 0; }
  somar(v) {
    const t = this.soma + v;
    if (Math.abs(this.soma) >= Math.abs(v)) this.comp += (this.soma - t) + v;
    else this.comp += (v - t) + this.soma;
    this.soma = t;
  }
  total() { return this.soma + this.comp; }
}

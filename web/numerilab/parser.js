/**
 * Analisador léxico e sintático próprio (descida recursiva). Espelha numerilab/parser.py.
 * Nada de eval, Function ou equivalentes. Gramática e semântica em docs/GRAMATICA.md (dentro de web/):
 * -2^2 = -4, 2^3^2 = 512, 8/2/2 = 2, sem multiplicação implícita, decimal só com ponto.
 */
import { ErroNumerilab } from './errors.js';
import { formatarNumero } from './formatacao.js';

export const MAX_EXPRESSAO = 500;
export const MAX_PROFUNDIDADE = 64;
export const MAX_NOS = 256;
export const CONSTANTES = { pi: Math.PI, e: Math.E, tau: 2 * Math.PI };
const MENOR_NORMAL = 2.2250738585072014e-308;
const SUBSTITUICOES = { '\u2212': '-', '\u00d7': '*', '\u00f7': '/' };

export const ARIDADE = {
  sin: 1, cos: 1, tan: 1, asin: 1, acos: 1, atan: 1, sinh: 1, cosh: 1, tanh: 1,
  exp: 1, ln: 1, log10: 1, log2: 1, sqrt: 1, abs: 1, floor: 1, ceil: 1, sign: 1,
  rad: 1, deg: 1, atan2: 2, min: null, max: null,
};

const erro = (codigo, mensagem, posicao) =>
  new ErroNumerilab(codigo, mensagem, posicao === undefined ? {} : { posicao });
const digito = (c) => c >= '0' && c <= '9';
const letra = (c) => (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c === '_';

export function tokenizar(texto) {
  if (typeof texto !== 'string' || texto.trim() === '') throw erro('expressao-vazia', 'A expressão está vazia.');
  if (texto.length > MAX_EXPRESSAO) throw erro('expressao-longa', `A expressão passa de ${MAX_EXPRESSAO} caracteres.`);
  const tokens = [];
  let i = 0;
  const n = texto.length;
  while (i < n) {
    const c = SUBSTITUICOES[texto[i]] ?? texto[i];
    if (' \t\r\n'.includes(c)) { i += 1; }
    else if ('+-*/^'.includes(c)) { tokens.push(['op', c, i]); i += 1; }
    else if (c === '(') { tokens.push(['(', c, i]); i += 1; }
    else if (c === ')') { tokens.push([')', c, i]); i += 1; }
    else if (c === ',' || c === ';') { tokens.push([',', c, i]); i += 1; }
    else if (digito(c) || c === '.') {
      let j = i;
      let digitos = 0;
      while (j < n && digito(texto[j])) { j += 1; digitos += 1; }
      if (j < n && texto[j] === '.') {
        j += 1;
        while (j < n && digito(texto[j])) { j += 1; digitos += 1; }
      }
      if (digitos === 0 || (j < n && texto[j] === '.')) {
        throw erro('numero-malformado', `Número mal formado perto da posição ${i + 1}.`, i);
      }
      const mantissaFim = j;
      if (j < n && (texto[j] === 'e' || texto[j] === 'E')) {
        let k = j + 1;
        if (k < n && (texto[k] === '+' || texto[k] === '-')) k += 1;
        const inicioExp = k;
        while (k < n && digito(texto[k])) k += 1;
        if (k > inicioExp) j = k;
      }
      const literal = texto.slice(i, j);
      const valor = Number(literal);
      if (!Number.isFinite(valor)) throw erro('overflow', `O número ${literal} não cabe em ponto flutuante de 64 bits.`, i);
      if (valor === 0 && /[1-9]/.test(texto.slice(i, mantissaFim))) {
        throw erro('underflow', `O número ${literal} é menor que o menor valor representável.`, i);
      }
      tokens.push(['num', valor, i]);
      i = j;
    } else if (letra(c)) {
      let j = i + 1;
      while (j < n && (letra(texto[j]) || digito(texto[j]))) j += 1;
      tokens.push(['id', texto.slice(i, j), i]);
      i = j;
    } else {
      throw erro('caractere-invalido', `Caractere inválido '${texto[i]}' na posição ${i + 1}.`, i);
    }
  }
  tokens.push(['fim', null, n]);
  return tokens;
}

class Parser {
  constructor(tokens, variaveis) {
    this.t = tokens; this.i = 0; this.variaveis = [...variaveis]; this.nos = 0; this.prof = 0;
  }
  olhar() { return this.t[this.i]; }
  consumir() { return this.t[this.i++]; }
  no(n) {
    this.nos += 1;
    if (this.nos > MAX_NOS) throw erro('complexidade-excessiva', `A expressão tem mais de ${MAX_NOS} elementos.`);
    return n;
  }
  entrar() {
    this.prof += 1;
    if (this.prof > MAX_PROFUNDIDADE) throw erro('aninhamento-excessivo', `Aninhamento maior que ${MAX_PROFUNDIDADE} níveis.`);
  }
  sair() { this.prof -= 1; }

  analisar() {
    const no = this.soma();
    const [tipo, , pos] = this.olhar();
    if (tipo === 'fim') return no;
    if (tipo === ')') throw erro('parentese-inesperado', `Parêntese ')' sem abertura na posição ${pos + 1}.`, pos);
    if (tipo === ',') {
      throw erro('virgula-decimal', `Vírgula fora de uma chamada de função (posição ${pos + 1}). Use ponto como separador decimal.`, pos);
    }
    throw erro('token-inesperado', `Elemento inesperado na posição ${pos + 1}.`, pos);
  }
  soma() {
    let no = this.produto();
    while (this.olhar()[0] === 'op' && '+-'.includes(this.olhar()[1])) {
      const op = this.consumir()[1];
      no = this.no(['bin', op, no, this.produto()]);
    }
    return no;
  }
  produto() {
    let no = this.unario();
    while (this.olhar()[0] === 'op' && '*/'.includes(this.olhar()[1])) {
      const op = this.consumir()[1];
      no = this.no(['bin', op, no, this.unario()]);
    }
    return no;
  }
  unario() {
    const [tipo, valor] = this.olhar();
    if (tipo === 'op' && (valor === '+' || valor === '-')) {
      this.consumir();
      this.entrar();
      const operando = this.unario();
      this.sair();
      return valor === '+' ? operando : this.no(['neg', operando]);
    }
    return this.potencia();
  }
  potencia() {
    const base = this.primario();
    if (this.olhar()[0] === 'op' && this.olhar()[1] === '^') {
      this.consumir();
      this.entrar();
      const expoente = this.unario();
      this.sair();
      return this.no(['bin', '^', base, expoente]);
    }
    return base;
  }
  primario() {
    const [tipo, valor, pos] = this.consumir();
    if (tipo === 'num') return this.no(['num', valor]);
    if (tipo === 'id') {
      if (this.olhar()[0] === '(') return this.chamada(valor, pos);
      if (valor in CONSTANTES) return this.no(['num', CONSTANTES[valor]]);
      if (this.variaveis.includes(valor)) return this.no(['var', valor]);
      if (valor in ARIDADE) {
        throw erro('variavel-desconhecida', `'${valor}' é uma função e precisa de parênteses, como ${valor}(...).`, pos);
      }
      throw erro('variavel-desconhecida', `Símbolo desconhecido '${valor}'.`, pos);
    }
    if (tipo === '(') {
      this.entrar();
      const no = this.soma();
      const [tp, , pp] = this.olhar();
      if (tp === 'fim') throw erro('parentese-nao-fechado', `Falta fechar o parêntese aberto na posição ${pos + 1}.`, pos);
      if (tp === ',') {
        throw erro('virgula-decimal', `Vírgula fora de uma chamada de função (posição ${pp + 1}). Use ponto como separador decimal.`, pp);
      }
      if (tp !== ')') throw erro('token-inesperado', `Elemento inesperado na posição ${pp + 1}.`, pp);
      this.consumir();
      this.sair();
      return no;
    }
    if (tipo === 'fim') throw erro('fim-inesperado', 'A expressão termina antes de estar completa.', pos);
    throw erro('token-inesperado', `Elemento inesperado na posição ${pos + 1}.`, pos);
  }
  chamada(nome, pos) {
    if (!(nome in ARIDADE)) throw erro('funcao-desconhecida', `Função desconhecida '${nome}'.`, pos);
    this.consumir();
    this.entrar();
    const args = [];
    if (this.olhar()[0] === ')') {
      this.consumir();
    } else {
      args.push(this.soma());
      while (this.olhar()[0] === ',') { this.consumir(); args.push(this.soma()); }
      const [tp, , pp] = this.olhar();
      if (tp === 'fim') throw erro('parentese-nao-fechado', `Falta fechar o parêntese da chamada de '${nome}'.`, pos);
      if (tp !== ')') throw erro('token-inesperado', `Elemento inesperado na posição ${pp + 1}.`, pp);
      this.consumir();
    }
    this.sair();
    const esperado = ARIDADE[nome];
    if ((esperado === null && args.length < 2) || (esperado !== null && args.length !== esperado)) {
      const quant = esperado === null ? 'pelo menos 2' : String(esperado);
      throw erro('aridade-invalida', `'${nome}' espera ${quant} argumento(s) e recebeu ${args.length}.`, pos);
    }
    return this.no(['call', nome, args]);
  }
}

export function compilar(texto, variaveis = ['x']) {
  return new Parser(tokenizar(texto), variaveis).analisar();
}

function registrar(avisos, codigo) {
  if (avisos && !avisos.includes(codigo)) avisos.push(codigo);
}

function checar(r, avisos, verificarUnderflow = false, entradasNaoNulas = false) {
  if (Number.isNaN(r)) throw new ErroNumerilab('dominio-invalido', 'A operação não tem resultado real.');
  if (!Number.isFinite(r)) throw new ErroNumerilab('overflow', 'O resultado excede o maior valor representável (overflow).');
  if (verificarUnderflow && entradasNaoNulas) {
    if (r === 0) registrar(avisos, 'underflow-zero');
    else if (Math.abs(r) < MENOR_NORMAL) registrar(avisos, 'underflow-subnormal');
  }
  return r;
}

function potencia(a, b, avisos) {
  if (a === 0 && b < 0) throw new ErroNumerilab('divisao-por-zero', 'Zero elevado a expoente negativo é divisão por zero.');
  if (a < 0 && b !== Math.floor(b)) {
    throw new ErroNumerilab('dominio-invalido', 'Base negativa com expoente fracionário não tem resultado real.');
  }
  return checar(Math.pow(a, b), avisos, true, a !== 0);
}

function funcao(nome, v, avisos) {
  let r;
  switch (nome) {
    case 'sin': r = Math.sin(v[0]); break;
    case 'cos': r = Math.cos(v[0]); break;
    case 'tan': r = Math.tan(v[0]); break;
    case 'atan': r = Math.atan(v[0]); break;
    case 'sinh': r = Math.sinh(v[0]); break;
    case 'cosh': r = Math.cosh(v[0]); break;
    case 'tanh': r = Math.tanh(v[0]); break;
    case 'exp': return checar(Math.exp(v[0]), avisos, true, true);
    case 'asin': case 'acos':
      if (Math.abs(v[0]) > 1) throw new ErroNumerilab('dominio-invalido', `${nome} só aceita valores entre -1 e 1.`);
      r = nome === 'asin' ? Math.asin(v[0]) : Math.acos(v[0]);
      break;
    case 'ln': case 'log10': case 'log2':
      if (v[0] <= 0) throw new ErroNumerilab('dominio-invalido', `${nome} só aceita valores positivos.`);
      r = nome === 'ln' ? Math.log(v[0]) : nome === 'log10' ? Math.log10(v[0]) : Math.log2(v[0]);
      break;
    case 'sqrt':
      if (v[0] < 0) throw new ErroNumerilab('dominio-invalido', 'sqrt não aceita valores negativos.');
      r = Math.sqrt(v[0]);
      break;
    case 'abs': r = Math.abs(v[0]); break;
    case 'floor': r = Math.floor(v[0]); break;
    case 'ceil': r = Math.ceil(v[0]); break;
    case 'sign': r = v[0] === 0 ? 0 : (v[0] > 0 ? 1 : -1); break;
    case 'rad': r = v[0] * Math.PI / 180; break;
    case 'deg': r = v[0] * 180 / Math.PI; break;
    case 'atan2': r = Math.atan2(v[0], v[1]); break;
    case 'min': r = Math.min(...v); break;
    case 'max': r = Math.max(...v); break;
    default: throw new ErroNumerilab('funcao-desconhecida', `Função desconhecida '${nome}'.`);
  }
  return checar(r, avisos);
}

export function avaliar(no, variaveis = {}, avisos = null) {
  switch (no[0]) {
    case 'num': return no[1];
    case 'var': return variaveis[no[1]];
    case 'neg': return -avaliar(no[1], variaveis, avisos);
    case 'bin': {
      const op = no[1];
      const a = avaliar(no[2], variaveis, avisos);
      const b = avaliar(no[3], variaveis, avisos);
      if (op === '+') return checar(a + b, avisos);
      if (op === '-') return checar(a - b, avisos);
      if (op === '*') return checar(a * b, avisos, true, a !== 0 && b !== 0);
      if (op === '/') {
        if (b === 0) throw new ErroNumerilab('divisao-por-zero', 'Divisão por zero.');
        return checar(a / b, avisos, true, a !== 0);
      }
      return potencia(a, b, avisos);
    }
    default: {
      const valores = no[2].map((arg) => avaliar(arg, variaveis, avisos));
      return funcao(no[1], valores, avisos);
    }
  }
}

export function avaliarExpressao(texto, variaveis = {}) {
  const vars = {};
  for (const [k, v] of Object.entries(variaveis)) vars[k] = Number(v);
  const ast = compilar(texto, Object.keys(vars));
  const avisos = [];
  const valor = avaliar(ast, vars, avisos);
  return { valor, avisos };
}

export function criarFuncao(texto, variavel = 'x', avisos = null) {
  const ast = compilar(texto, [variavel]);
  const f = (x) => avaliar(ast, { [variavel]: Number(x) }, avisos);
  f.expressao = texto;
  return f;
}

export function paraTexto(no) {
  switch (no[0]) {
    case 'num': return formatarNumero(no[1], 15, false);
    case 'var': return no[1];
    case 'neg': return '(-' + paraTexto(no[1]) + ')';
    case 'bin': return '(' + paraTexto(no[2]) + ' ' + no[1] + ' ' + paraTexto(no[3]) + ')';
    default: return no[1] + '(' + no[2].map(paraTexto).join(', ') + ')';
  }
}

export function etapas(no, variaveis = {}) {
  const saida = [];
  const visitar = (n) => {
    const valor = avaliar(n, variaveis);
    if (n[0] !== 'num' && n[0] !== 'var') {
      const filhos = n[0] === 'bin' ? n.slice(2, 4) : n[0] === 'neg' ? n.slice(1, 2) : n[2];
      filhos.forEach(visitar);
      saida.push({ texto: paraTexto(n), valor });
    }
    return valor;
  };
  visitar(no);
  return saida;
}

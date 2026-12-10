/** Derivação numérica por diferenças finitas. Espelha numerilab/derivacao.py.
 *
 * Passo não representável (x + h == x em double) levanta 'passo-nao-representavel'
 * em vez de devolver um resultado enganoso; cancelamento catastrófico no numerador
 * emite 'cancelamento-numerico'. No esquema central o valor devolvido é a
 * aproximação refinada D(h/2) e erro_estimado é |D(h/2) - D(h)| / 3, a estimativa
 * coerente com o valor devolvido (o erro da original D(h) seria 4·|Δ|/3). Se h/2
 * colapsa na precisão de 64 bits: valor D(h), erro null, aviso 'refinamento-indisponivel'.
 */
import { ErroNumerilab } from './errors.js';
import { H_DIFERENCA_CENTRAL, avaliarFuncao, exigirFinito } from './util.js';

export const METODOS_DERIVACAO = ['central', 'progressiva', 'regressiva'];

const EPS64 = 2.220446049250313e-16;

function diferenca(f, x, h, metodo) {
  const a = metodo === 'progressiva' ? x : x - h;
  const b = metodo === 'regressiva' ? x : x + h;
  const largura = b - a;
  if (!Number.isFinite(largura)) throw new ErroNumerilab('nao-finito', 'Os pontos ou a distância entre eles excedem a precisão de 64 bits.');
  const fa = avaliarFuncao(f, a); const fb = avaliarFuncao(f, b);
  return [(fb - fa) / largura, fb - fa, Math.max(Math.abs(fa), Math.abs(fb))];
}

function pontosDistintos(x, h, metodo) {
  if ((metodo === 'central' || metodo === 'progressiva') && x + h === x) return false;
  if ((metodo === 'central' || metodo === 'regressiva') && x - h === x) return false;
  return true;
}

export function derivadaNumerica(f, x, metodo = 'central', h = null) {
  x = exigirFinito(x, 'x');
  if (!METODOS_DERIVACAO.includes(metodo)) {
    throw new ErroNumerilab('parametro-invalido', 'O método precisa ser central, progressiva ou regressiva.');
  }
  if (h === null || h === undefined) h = H_DIFERENCA_CENTRAL * Math.max(1, Math.abs(x));
  else {
    h = exigirFinito(h, 'h');
    if (h <= 0) throw new ErroNumerilab('parametro-invalido', 'O passo h precisa ser positivo.');
  }
  if (!pontosDistintos(x, h, metodo)) {
    throw new ErroNumerilab('passo-nao-representavel',
      `O passo h = ${h} não é representável em x = ${x}: os pontos de avaliação coincidem em ponto ` +
      `flutuante de 64 bits e a diferença finita não mede variação (o menor passo distinguível nessa ` +
      `região é da ordem de ${Math.max(1, Math.abs(x)) * EPS64}). Aumente h.`);
  }
  const avisos = [];
  let [valor, dif, escala] = diferenca(f, x, h, metodo);
  if (!Number.isFinite(valor)) throw new ErroNumerilab('nao-finito', 'A diferença finita produziu um valor não finito.');
  let erro = null;
  if (metodo === 'central') {
    if (!pontosDistintos(x, h / 2, metodo) || x + h / 2 === x + h || x - h / 2 === x - h) {
      avisos.push('refinamento-indisponivel');
    } else {
      const ref = diferenca(f, x, h / 2, metodo);
      if (!Number.isFinite(ref[0])) throw new ErroNumerilab('nao-finito', 'A diferença finita produziu um valor não finito.');
      erro = Math.abs(ref[0] - valor) / 3;
      if (!Number.isFinite(erro)) throw new ErroNumerilab('nao-finito', 'A estimativa de Richardson excede a precisão de 64 bits.');
      valor = ref[0]; dif = ref[1]; escala = ref[2];
      if (erro > 1e-6 * Math.max(1, Math.abs(valor))) avisos.push('erro-de-truncamento-alto');
    }
  } else {
    avisos.push('erro-de-truncamento-o-h');
  }
  if (escala > 0 && Math.abs(dif) / escala < 8 * EPS64) avisos.push('cancelamento-numerico');
  return { valor, erro_estimado: erro, h, metodo, avisos };
}

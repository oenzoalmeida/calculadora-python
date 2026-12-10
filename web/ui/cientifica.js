import { h, limpar, tabela, aviso, campo, valor, numero, marcarAoEditar } from './dom.js';
import { textoErro } from './textos.js';
import {
  ErroNumerilab, compilar, avaliar, etapas, paraTexto, formatarNumero, MAX_EXPRESSAO, MAX_PROFUNDIDADE, MAX_NOS,
} from '../numerilab/index.js';

const EXEMPLOS = ['-2^2', '2^3^2', 'sin(pi/6)', 'sqrt(2)^2 - 2', '1e3 + 0.5', 'atan2(1, -1)', 'ln(x) + x', '1/0'];

export function montar(raiz) {
  const saida = h('div', { id: 'cientifica-saida', 'aria-live': 'polite' });
  const exemplos = h('div', { class: 'chips', role: 'group', 'aria-label': 'Exemplos' },
    EXEMPLOS.map((e) => h('button', { type: 'button', class: 'chip mono', texto: e, onclick: () => {
      document.getElementById('cient-expr').value = e; calcular();
    } })));
  raiz.append(
    h('header', { class: 'painel-cab' },
      h('h2', { texto: 'Calculadora científica' }),
      h('p', { texto: 'Digite uma expressão. O analisador é próprio (descida recursiva): nada passa por eval. Ângulos em radianos; use rad() e deg() para converter.' })),
    h('form', { class: 'form', id: 'cient-form', onsubmit: (ev) => { ev.preventDefault(); calcular(); } },
      campo('cient-expr', 'Expressão', 'sin(pi/6) + 2^3^2', { larga: true, ajuda: `Até ${MAX_EXPRESSAO} caracteres, ${MAX_PROFUNDIDADE} níveis de aninhamento, ${MAX_NOS} elementos. Decimal com ponto; vírgula separa argumentos.` }),
      campo('cient-x', 'Valor de x (opcional)', '2', { inputmode: 'decimal' }),
      h('button', { type: 'submit', class: 'botao', texto: 'Calcular' })),
    exemplos, saida);
  document.getElementById('cient-expr').value = 'sin(pi/6) + 2^3^2';
  marcarAoEditar(document.getElementById('cient-form'), saida);
  calcular();

  function calcular() {
    limpar(saida);
    const texto = valor('cient-expr');
    const x = numero('cient-x');
    const vars = Number.isFinite(x) ? { x } : {};
    try {
      const ast = compilar(texto, Object.keys(vars));
      const avisos = [];
      const resultado = avaliar(ast, vars, avisos);
      saida.append(
        h('p', { class: 'resultado-grande mono' }, h('span', { class: 'rotulo', texto: 'Resultado' }), formatarNumero(resultado)),
        h('p', { class: 'nota mono', texto: 'Valor em double (17 dígitos): ' + formatarNumero(resultado, 17, false) + '. É aproximação em ponto flutuante, não valor exato.' }),
        h('p', { class: 'nota' }, h('strong', { texto: 'Forma com parênteses explícitos: ' }), h('code', { class: 'mono', texto: paraTexto(ast) })));
      for (const a of avisos) saida.append(aviso('aviso', 'Aviso: ' + (a === 'underflow-zero' ? 'underflow, o resultado virou 0 sem ser zero matematicamente.' : 'underflow gradual, o resultado é subnormal e perde dígitos.')));
      const passos = etapas(ast, vars);
      if (passos.length) {
        saida.append(h('h3', { texto: 'Etapas de cálculo (ordem em que a árvore é avaliada)' }),
          tabela('Etapas da avaliação', ['#', 'Subexpressão', 'Valor'], passos.map((p, i) => [String(i + 1), p.texto, formatarNumero(p.valor, 15, false)])));
      }
    } catch (e) {
      if (!(e instanceof ErroNumerilab)) throw e;
      saida.append(aviso('erro', textoErro(e)));
    }
  }
}

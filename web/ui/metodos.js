import { h, limpar, tabela, aviso, campo, selecao, valor, numero, marcarAoEditar } from './dom.js';
import { textoErro, textoMotivo, textoAviso, textoMedida } from './textos.js';
import { desenhar } from './grafico.js';
import {
  ErroNumerilab, criarFuncao, bissecao, falsaPosicao, newton, secante, derivadaNumerica,
  trapezios, simpson, lagrange, newtonDiferencasDivididas, formatarNumero,
} from '../numerilab/index.js';

const f = (v) => (v === null || v === undefined ? '-' : formatarNumero(v, 12, false));
const fm = (v) => (v === null || v === undefined ? '-' : textoMedida(v, f(v)));
const METODOS = [
  ['bissecao', 'Raízes: bisseção'], ['falsa-posicao', 'Raízes: falsa posição (Illinois)'],
  ['newton', 'Raízes: Newton-Raphson'], ['secante', 'Raízes: secante'],
  ['derivada', 'Derivação: diferenças finitas'],
  ['trapezios', 'Integração: trapézios compostos'], ['simpson', 'Integração: Simpson composto'],
  ['lagrange', 'Interpolação: Lagrange'], ['newton-dd', 'Interpolação: Newton (diferenças divididas)'],
];
const PADROES = {
  bissecao: { expr: 'x^3 - x - 2', a: '1', b: '2', tol: '1e-10' },
  'falsa-posicao': { expr: 'x^10 - 1', a: '0', b: '2', tol: '1e-10' },
  derivada: { expr: 'sin(x)', x: '1' },
  newton: { expr: 'x^3 - x - 2', df: '3*x^2 - 1', x0: '1.5', tol: '1e-12' },
  secante: { expr: 'x^3 - x - 2', x0: '1', x1: '2', tol: '1e-12' },
  trapezios: { expr: 'sin(x)', a: '0', b: '3.141592653589793', n: '16' },
  simpson: { expr: 'sin(x)', a: '0', b: '3.141592653589793', n: '16' },
  lagrange: { xs: '0, 1, 2, 3', ys: '1, 3, 7, 13', x: '1.5' },
  'newton-dd': { xs: '0, 1, 2, 3', ys: '1, 3, 7, 13', x: '1.5' },
};
const HIPOTESES = {
  bissecao: 'Garantia: f contínua em [a, b] e f(a)·f(b) < 0. Erro após n passos: no máximo (b − a)/2ⁿ. O programa não consegue verificar continuidade.',
  'falsa-posicao': 'Mesmas hipóteses da bisseção (f contínua, troca de sinal). A reta pelos extremos costuma acelerar, mas um extremo pode travar; a variante Illinois divide à metade o peso do lado repetido e mantém a convergência. A parada é por resíduo |f(x)| ou pela distância máxima aos extremos.',
  derivada: 'Diferença finita: truncamento O(h²) no esquema central e O(h) nos unilaterais, somado ao arredondamento de subtrair valores quase iguais. O h automático equilibra os dois; no central o erro é estimado comparando h e h/2 (Richardson).',
  newton: 'Ordem 2 se f ∈ C² perto de uma raiz simples (f′(r) ≠ 0) e x0 está próximo. Em raiz múltipla a ordem cai para 1. Sem derivada informada, usa diferença central.',
  secante: 'Ordem (1+√5)/2 ≈ 1,618 sob hipóteses análogas às de Newton. Falha se f(x_{k−1}) = f(x_k).',
  trapezios: 'Erro O(h²) se f ∈ C²[a, b]. Singularidades e saltos invalidam a ordem. A estimativa de erro (Richardson, n e 2n) só vale sob a mesma suavidade.',
  simpson: 'Erro O(h⁴) se f ∈ C⁴[a, b]; n par. Com singularidade na derivada (como √x em 0) a ordem cai (cerca de 1,5 nesse caso).',
  lagrange: 'Interpola o polinômio único de grau n−1 pelos n pontos (nós distintos). Em ponto flutuante, só o experimento mostra o quanto o resultado difere do exato.',
  'newton-dd': 'Mesmo polinômio de Lagrange, em outra forma: tabela O(n²) uma vez, O(n) por avaliação. Nenhuma forma é “mais estável” em geral; veja o Laboratório.',
};

export function montar(raiz) {
  const campos = h('div', { class: 'campos', id: 'met-campos' });
  const saida = h('div', { id: 'met-saida', 'aria-live': 'polite' });
  raiz.append(
    h('header', { class: 'painel-cab' }, h('h2', { texto: 'Métodos numéricos' }),
      h('p', { texto: 'Onze algoritmos próprios: bisseção, falsa posição, Newton-Raphson, secante, derivação numérica, trapézios, Simpson, Lagrange, Newton por diferenças divididas, eliminação de Gauss e Gauss-Seidel (os dois últimos em Álgebra linear).' })),
    h('form', { class: 'form', id: 'met-form', onsubmit: (ev) => { ev.preventDefault(); executar(); } },
      selecao('met-metodo', 'Método', METODOS, 'bissecao'), campos,
      h('button', { type: 'submit', class: 'botao', texto: 'Executar' })),
    h('p', { class: 'nota', id: 'met-hipotese' }), saida);
  document.getElementById('met-metodo').addEventListener('change', montarCampos);
  marcarAoEditar(document.getElementById('met-form'), saida);
  function montarCampos() {
    const m = valor('met-metodo');
    limpar(campos);
    const p = PADROES[m];
    for (const [k, v] of Object.entries(p)) {
      const rot = { expr: 'f(x)', df: "f′(x) (opcional, vazio = numérica)", a: 'a', b: 'b', tol: 'Tolerância', x0: 'x0', x1: 'x1', n: 'Subintervalos n', xs: 'Nós x (separados por vírgula)', ys: 'Valores y', x: m === 'derivada' ? 'Ponto x' : 'Avaliar em x' }[k];
      campos.append(campo('met-' + k, rot, v, { larga: ['expr', 'df', 'xs', 'ys'].includes(k) }));
    }
    if (m === 'derivada') {
      campos.append(selecao('met-esquema', 'Esquema', [
        ['central', 'Central (erro O(h²))'], ['progressiva', 'Progressiva (erro O(h))'], ['regressiva', 'Regressiva (erro O(h))'],
      ], 'central'));
    }
    document.getElementById('met-hipotese').textContent = 'Hipóteses: ' + HIPOTESES[m];
    limpar(saida);
    saida.classList.remove('desatualizado');
  }
  const lista = (id) => valor(id).split(/[,;\s]+/).filter(Boolean).map(Number);
  function executar() {
    limpar(saida);
    const m = valor('met-metodo');
    try {
      if (['bissecao', 'falsa-posicao', 'newton', 'secante'].includes(m)) raizes(m);
      else if (m === 'derivada') derivacao();
      else if (m === 'trapezios' || m === 'simpson') integracao(m);
      else interpolacao(m);
    } catch (e) {
      if (!(e instanceof ErroNumerilab)) throw e;
      saida.append(aviso('erro', textoErro(e)));
    }
  }
  function raizes(m) {
    const fx = criarFuncao(valor('met-expr'));
    const tol = numero('met-tol');
    const r = m === 'bissecao' ? bissecao(fx, numero('met-a'), numero('met-b'), tol)
      : m === 'falsa-posicao' ? falsaPosicao(fx, numero('met-a'), numero('met-b'), tol)
        : m === 'newton' ? newton(fx, numero('met-x0'), valor('met-df').trim() ? criarFuncao(valor('met-df')) : null, tol)
          : secante(fx, numero('met-x0'), numero('met-x1'), tol);
    const textoErroEst = r.erro_estimado === null
      ? 'sem estimativa: não houve passo útil anterior'
      : fm(r.erro_estimado);
    saida.append(
      h('p', { class: 'resultado-grande mono' }, h('span', { class: 'rotulo', texto: r.convergiu ? 'Raiz aproximada' : (r.motivo.startsWith('residuo-zero') ? 'Encerramento por resíduo nulo em ponto flutuante (NÃO é convergência demonstrada)' : 'Última aproximação (NÃO convergiu)') }), f(r.raiz)),
      tabela('Resumo', ['Grandeza', 'Valor'], [
        ['Erro estimado (pelo método)', textoErroEst], ['Resíduo |f(x)| no ponto final', fm(r.residuo)], ['Iterações', String(r.n_iteracoes)],
        ['Motivo de parada', textoMotivo(r.motivo)], ['Ordem observada', r.ordem_observada === null ? 'sem dados suficientes' : r.ordem_observada.toFixed(2)],
      ], { primeiraColunaCabecalho: true, mono: false }),
      aviso('nota', 'O erro estimado vem do próprio método (distância máxima aos extremos ou último passo). Não é o erro em relação à raiz verdadeira, que é desconhecida aqui; o Laboratório comparativo mostra esse erro em casos com referência conhecida.'));
    for (const a of r.avisos) saida.append(aviso('aviso', textoAviso(a)));
    const porIntervalo = m === 'bissecao' || m === 'falsa-posicao';
    const cab = porIntervalo ? ['k', 'a', 'b', 'x', 'f(x)', 'Distância máx. aos extremos'] : ['k', 'x', 'f(x)', 'Passo'];
    const linhas = r.iteracoes.map((l) => (porIntervalo ? [l.k, l.a, l.b, l.x, l.fx, l.erro] : [l.k, l.x, l.fx, l.erro]).map((v, i) => (i === 0 ? String(v) : v === null ? 'sem estimativa' : f(v))));
    const canvas = h('canvas', { class: 'grafico', width: '640', height: '300' });
    const pts = r.iteracoes.map((l) => [l.k, l.erro]).filter((p) => p[1] > 0);
    saida.append(h('figure', {}, canvas, h('figcaption', { texto: 'Convergência: erro estimado por iteração (escala log). Os mesmos dados estão na tabela abaixo.' })));
    desenhar(canvas, [{ nome: 'erro estimado', pontos: pts, tipo: 'ambos' }], {
      logY: true, titulo: 'Convergência', descricao: `Erro estimado em escala logarítmica ao longo de ${r.n_iteracoes} iterações, terminando em ${r.erro_estimado === null ? 'valor sem estimativa' : f(r.erro_estimado)}.`,
    });
    saida.append(tabela('Tabela de iterações', cab, linhas));
  }
  function integracao(m) {
    const fx = criarFuncao(valor('met-expr'));
    const a = numero('met-a'); const b = numero('met-b'); const n = Math.round(numero('met-n'));
    const r = (m === 'trapezios' ? trapezios : simpson)(fx, a, b, n);
    saida.append(
      h('p', { class: 'resultado-grande mono' }, h('span', { class: 'rotulo', texto: 'Integral aproximada' }), f(r.valor)),
      tabela('Resumo', ['Grandeza', 'Valor'], [
        ['Subintervalos n', String(r.n)], ['Passo h', f(r.h)], ['Ordem teórica (sob suavidade)', String(r.ordem_teorica)],
        ['Erro estimado (Richardson)', f(r.erro_estimado)], ['Avaliações de f', String(r.avaliacoes)],
      ], { primeiraColunaCabecalho: true, mono: false }),
      aviso('nota', 'O valor é uma aproximação, com erro de truncamento (a regra) e de arredondamento (a soma, compensada por Neumaier). A estimativa de erro supõe a suavidade citada acima.'));
    for (const av of r.avisos) saida.append(aviso('aviso', textoAviso(av)));
    const N = 300; const curva = Array.from({ length: N + 1 }, (_, i) => { const x = a + (b - a) * i / N; try { return [x, fx(x)]; } catch { return null; } });
    const nos = Array.from({ length: Math.min(r.n, 64) + 1 }, (_, i) => { const x = a + (b - a) * i / Math.min(r.n, 64); try { return [x, fx(x)]; } catch { return null; } });
    const canvas = h('canvas', { class: 'grafico', width: '640', height: '300' });
    saida.append(h('figure', {}, canvas, h('figcaption', { texto: 'Integrando e nós usados (no máximo 64 mostrados).' })));
    desenhar(canvas, [{ nome: 'f(x)', pontos: curva }, { nome: 'nós', pontos: nos, tipo: 'pontos' }], { titulo: 'Integrando', descricao: `Gráfico de f entre ${a} e ${b} com os nós da regra.` });
    saida.append(tabela('Amostra do integrando', ['x', 'f(x)'], curva.filter((_, i) => i % 30 === 0 && _).map((p) => [f(p[0]), f(p[1])])));
  }
  function derivacao() {
    const fx = criarFuncao(valor('met-expr'));
    const x = numero('met-x');
    const esquema = valor('met-esquema');
    const r = derivadaNumerica(fx, x, esquema);
    saida.append(
      h('p', { class: 'resultado-grande mono' }, h('span', { class: 'rotulo', texto: `f′(${f(x)}) aproximada (${esquema})` }), f(r.valor)),
      tabela('Resumo', ['Grandeza', 'Valor'], [
        ['Passo h', f(r.h)],
        ['Erro estimado (Richardson)', r.erro_estimado === null ? 'sem estimativa' : fm(r.erro_estimado)],
      ], { primeiraColunaCabecalho: true, mono: false }),
      aviso('nota', 'O valor vem de uma diferença finita: truncamento da fórmula mais arredondamento de subtrair valores quase iguais. No esquema central a diferença entre as aproximações em h e h/2, dividida por três, estima o erro de truncamento da aproximação refinada. Não é uma cota.'));
    for (const a of r.avisos) saida.append(aviso('aviso', textoAviso(a)));
    // Sem gráfico: na escala de 4h os eixos arredondariam todos os rótulos para o mesmo valor.
  }
  function interpolacao(m) {
    const xs = lista('met-xs'); const ys = lista('met-ys'); const x = numero('met-x');
    const r = (m === 'lagrange' ? lagrange : newtonDiferencasDivididas)(xs, ys, x);
    saida.append(
      h('p', { class: 'resultado-grande mono' }, h('span', { class: 'rotulo', texto: `P(${f(x)})` }), f(r.valor)),
      tabela('Resumo', ['Grandeza', 'Valor'], [['Pontos', String(xs.length)], ['Grau do polinômio', String(xs.length - 1)], ['Operações aritméticas (contagem)', String(r.operacoes)]].concat(
        r.coeficientes ? [['Coeficientes de Newton', r.coeficientes.map(f).join('; ')]] : []), { primeiraColunaCabecalho: true, mono: false }));
    for (const av of r.avisos) saida.append(aviso('aviso', textoAviso(av)));
    const o = [...xs].sort((p, q) => p - q); const lo = Math.min(o[0], x); const hi = Math.max(o[o.length - 1], x);
    const curva = Array.from({ length: 201 }, (_, i) => { const t = lo + (hi - lo) * i / 200; return [t, lagrange(xs, ys, t).valor]; });
    const canvas = h('canvas', { class: 'grafico', width: '640', height: '300' });
    saida.append(h('figure', {}, canvas, h('figcaption', { texto: 'Polinômio interpolador, nós (círculos) e o ponto avaliado.' })));
    desenhar(canvas, [{ nome: 'P(x)', pontos: curva }, { nome: 'nós', pontos: xs.map((v, i) => [v, ys[i]]), tipo: 'pontos' }, { nome: 'P(x₀)', pontos: [[x, r.valor]], tipo: 'pontos' }],
      { titulo: 'Interpolação', descricao: `Polinômio de grau ${xs.length - 1} passando por ${xs.length} pontos, avaliado em ${f(x)}.` });
    saida.append(tabela('Nós', ['x', 'y'], xs.map((v, i) => [f(v), f(ys[i])])));
  }
  montarCampos();
}

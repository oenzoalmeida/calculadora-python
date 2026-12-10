import { h, limpar, tabela, aviso, selecao, campo, valor, numero, marcarAoEditar } from './dom.js';
import { desenhar, CORES } from './grafico.js';
import { textoErro, textoMotivo, textoAviso, textoMedida } from './textos.js';
import {
  ErroNumerilab, criarFuncao, bissecao, falsaPosicao, newton, secante, trapezios, simpson, lagrange, newtonDiferencasDivididas,
  nosIgualmenteEspacados, nosChebyshev, ordemObservada, formatarNumero,
} from '../numerilab/index.js';
import { executarBench, CASOS } from './bench.js';

const f = (v) => (v === null || v === undefined || Number.isNaN(v) ? '-' : formatarNumero(v, 6, false));
const fe = (v) => (v === null || v === undefined ? '-' : v === 0 ? '0' : v.toExponential(3));
const fmz = (v) => textoMedida(v, fe(v));

const RAIZES = {
  'x2': { expr: 'x^2-2', df: '2*x', a: 0, b: 2, x0: 1, x1: 2, raiz: 1.4142135623730951, rotulo: 'x² − 2 (raiz √2, simples)' },
  'cos': { expr: 'cos(x)-x', df: '-sin(x)-1', a: 0, b: 1, x0: 1, x1: 0, raiz: 0.7390851332151607, rotulo: 'cos(x) − x (raiz 0,739085…)' },
  'cub': { expr: 'x^3-x-2', df: '3*x^2-1', a: 1, b: 2, x0: 1.5, x1: 1, raiz: 1.5213797068045676, rotulo: 'x³ − x − 2 (raiz 1,52138…)' },
  'mult': { expr: '(x-1)^2*(x+2)', df: '2*(x-1)*(x+2)+(x-1)^2', a: 0.5, b: 3, x0: 3, x1: 2, raiz: 1, rotulo: '(x − 1)²(x + 2) (raiz dupla)', semBissecao: true },
};
const INTEGRAIS = {
  sen: { expr: 'sin(x)', a: 0, b: Math.PI, exato: 2, rotulo: 'sen x em [0, π] (exato 2, suave)' },
  exp: { expr: 'exp(x)', a: 0, b: 1, exato: Math.E - 1, rotulo: 'eˣ em [0, 1] (exato e − 1, suave)' },
  arc: { expr: '1/(1+x^2)', a: 0, b: 1, exato: Math.PI / 4, rotulo: '1/(1+x²) em [0, 1] (exato π/4)' },
  raiz: { expr: 'sqrt(x)', a: 0, b: 1, exato: 2 / 3, rotulo: '√x em [0, 1] (exato 2/3, sem suavidade)' },
  mod: { expr: 'abs(x-0.3)', a: 0, b: 1, exato: 0.29, rotulo: '|x − 0,3| em [0, 1] (exato 0,29)' },
};

export function montar(raiz) {
  const saida = h('div', { id: 'lab-saida', 'aria-live': 'polite' });
  raiz.append(
    h('header', { class: 'painel-cab' }, h('h2', { texto: 'Laboratório comparativo' }),
      h('p', { texto: 'Experimentos executados agora, no seu navegador, com os algoritmos do próprio NumeriLab. Nada aqui é resultado pré-calculado: mudou o parâmetro, rodou de novo. Os resultados do Python (com referências do mpmath) estão em docs/EXPERIMENTOS.md.' })),
    h('form', { class: 'form', id: 'lab-form', onsubmit: (ev) => { ev.preventDefault(); executar(); } },
      selecao('lab-exp', 'Experimento', [['raizes', 'Raízes: quatro métodos'], ['integracao', 'Integração: ordem de convergência'], ['interp', 'Interpolação: igualmente espaçados × Chebyshev'], ['bench', 'Desempenho (benchmark)']], 'raizes'),
      h('div', { id: 'lab-opcoes', class: 'campos' }),
      h('button', { type: 'submit', class: 'botao', texto: 'Executar experimento' })),
    saida);
  document.getElementById('lab-exp').addEventListener('change', opcoes);
  marcarAoEditar(document.getElementById('lab-form'), saida);
  function opcoes() {
    const o = limpar(document.getElementById('lab-opcoes'));
    const e = valor('lab-exp');
    if (e === 'raizes') o.append(selecao('lab-prob', 'Função', Object.entries(RAIZES).map(([k, v]) => [k, v.rotulo]), 'cub'), campo('lab-tol', 'Tolerância', '1e-13'));
    if (e === 'integracao') o.append(selecao('lab-prob', 'Integrando', Object.entries(INTEGRAIS).map(([k, v]) => [k, v.rotulo]), 'exp'), campo('lab-nmax', 'n máximo (potência de 2, até 65536)', '1024'));
    if (e === 'interp') o.append(campo('lab-gmax', 'Número máximo de nós (até 60)', '36'));
    if (e === 'bench') o.append(campo('lab-rep', 'Repetições por caso (3 a 50)', '15'));
    limpar(saida);
    saida.classList.remove('desatualizado');
  }
  async function executar() {
    limpar(saida);
    try {
      const e = valor('lab-exp');
      if (e === 'raizes') raizes(); else if (e === 'integracao') integracao(); else if (e === 'interp') interp(); else await bench();
    } catch (err) {
      if (!(err instanceof ErroNumerilab)) throw err;
      saida.append(aviso('erro', textoErro(err)));
    }
  }
  function grafico(titulo, series, opts, legenda) {
    const canvas = h('canvas', { class: 'grafico', width: '720', height: '340' });
    saida.append(h('figure', {}, canvas, h('figcaption', { texto: legenda })));
    desenhar(canvas, series, { titulo, ...opts });
  }

  function raizes() {
    const p = RAIZES[valor('lab-prob')]; const tol = numero('lab-tol');
    const fx = criarFuncao(p.expr); const dfx = criarFuncao(p.df);
    const rodadas = [];
    if (!p.semBissecao) rodadas.push(['Bisseção', bissecao(fx, p.a, p.b, tol, 200)], ['Falsa posição (Illinois)', falsaPosicao(fx, p.a, p.b, tol, 200)]);
    rodadas.push(['Newton (derivada exata)', newton(fx, p.x0, dfx, tol, 100)], ['Secante', secante(fx, p.x0, p.x1, tol, 100)]);
    const linhas = []; const series = [];
    rodadas.forEach(([nome, r], i) => {
      const reais = r.iteracoes.map((l) => Math.abs(l.x - p.raiz));
      const ord = nome === 'Bisseção' ? r.ordem_observada : ordemObservada(reais);
      linhas.push([nome, String(r.n_iteracoes), fmz(Math.abs(r.raiz - p.raiz)), fmz(Math.abs((r.raiz - p.raiz) / p.raiz)), fmz(Math.abs(r.residuo)), ord === null ? 'sem dados' : ord.toFixed(2), textoMotivo(r.motivo) + (r.avisos.length ? ` (${r.avisos.length} aviso(s))` : '')]);
      series.push({ nome, pontos: reais.map((e, k) => [k + 1, e]).filter((q) => q[1] > 0), tipo: 'ambos', cor: CORES[i] });
    });
    saida.append(tabela(`Comparação em ${p.rotulo}; raiz de referência ${formatarNumero(p.raiz, 17, false)}`,
      ['Método', 'Iterações', 'Erro absoluto × referência', 'Erro relativo × referência', 'Resíduo |f(x)|', 'Ordem observada', 'Motivo de parada'], linhas, { primeiraColunaCabecalho: true }));
    saida.append(aviso('nota', 'As colunas de erro medem a distância para a raiz de referência (conhecida de antemão): é o erro em relação à referência, não a estimativa que o próprio método daria. O resíduo é |f(x)| no ponto final; as duas medidas não precisam andar juntas.'));
    grafico('Erro × referência por iteração', series, { logY: true, descricao: 'Erro em relação à referência, em escala logarítmica, por iteração para cada método; as tabelas trazem os valores finais e a série completa.' }, 'Erro |x_k − r| em relação à referência por iteração (escala log). Inclinação mais íngreme significa convergência mais rápida.');
    const detalhes = h('details', {}, h('summary', { texto: 'Valores do gráfico por iteração' }));
    for (const [nome, r] of rodadas) {
      detalhes.append(tabela(nome, ['Iteração', 'x', 'Erro absoluto × referência'], r.iteracoes.map((l) => [String(l.k), fe(l.x), fmz(Math.abs(l.x - p.raiz))])));
    }
    saida.append(detalhes);
    saida.append(aviso('nota', p.semBissecao
      ? 'Raiz dupla: f não muda de sinal em torno de 1, então a bisseção e a falsa posição nem são aplicáveis. Newton perde a ordem quadrática (observada perto de 1) e a secante também desacelera.'
      : 'Bisseção: ordem pela cota do intervalo, cujo erro em relação à referência pode oscilar. Falsa posição, Newton e secante: ordem estimada pelos três últimos erros acima de 1e-15. É evidência empírica, não prova: ordens teóricas são 1 (bisseção), 2 (Newton) e cerca de 1,618 (secante), sob as hipóteses descritas em Métodos.'));
    rodadas.forEach(([, r]) => r.avisos.forEach((a) => saida.append(aviso('aviso', textoAviso(a)))));
  }

  function integracao() {
    const p = INTEGRAIS[valor('lab-prob')]; const nmax = Math.min(65536, Math.max(8, Math.round(numero('lab-nmax'))));
    const fx = criarFuncao(p.expr); const ns = [];
    for (let n = 4; n <= nmax; n *= 2) ns.push(n);
    const dados = { trapezios: [], simpson: [] };
    for (const n of ns) {
      dados.trapezios.push(Math.abs(trapezios(fx, p.a, p.b, n).valor - p.exato));
      dados.simpson.push(Math.abs(simpson(fx, p.a, p.b, n).valor - p.exato));
    }
    const ordem = (e, k) => (k === 0 || e[k] === 0 || e[k - 1] === 0 ? null : Math.log2(e[k - 1] / e[k]));
    saida.append(tabela(`Erro real em ${p.rotulo}`, ['n', 'Erro trapézios', 'Ordem obs.', 'Erro Simpson', 'Ordem obs.'], ns.map((n, k) => {
      const a = ordem(dados.trapezios, k); const b = ordem(dados.simpson, k);
      return [String(n), fmz(dados.trapezios[k]), a === null ? '-' : a.toFixed(2), fmz(dados.simpson[k]), b === null ? '-' : b.toFixed(2)];
    }), { primeiraColunaCabecalho: true }));
    grafico('Erro × n', [
      { nome: 'trapézios', pontos: ns.map((n, k) => [n, dados.trapezios[k]]).filter((q) => q[1] > 0), tipo: 'ambos' },
      { nome: 'Simpson', pontos: ns.map((n, k) => [n, dados.simpson[k]]).filter((q) => q[1] > 0), tipo: 'ambos' },
    ], { logX: true, logY: true, descricao: 'Erro real em função de n, em escala log-log, para trapézios e Simpson.' }, 'Erro real × n em escala log-log. A inclinação é a ordem de convergência.');
    saida.append(aviso('nota', 'Ordem teórica: 2 (trapézios) e 4 (Simpson) para integrandos suaves. Quando o erro chega perto de 1e-16 a ordem observada perde sentido (piso do arredondamento). Em √x e |x − 0,3| a hipótese de suavidade falha e as ordens observadas ficam abaixo das teóricas.'));
  }

  function interp() {
    const gmax = Math.min(60, Math.max(6, Math.round(numero('lab-gmax'))));
    const fr = (x) => 1 / (1 + 25 * x * x);
    const pts = Array.from({ length: 801 }, (_, i) => -1 + 2 * i / 800);
    const ns = []; for (let n = 4; n <= gmax; n += 2) ns.push(n);
    const eq = []; const ch = []; const dif = [];
    for (const n of ns) {
      let m1 = 0; let m2 = 0; let d = 0;
      const xe = nosIgualmenteEspacados(-1, 1, n); const ye = xe.map(fr);
      const xc = nosChebyshev(-1, 1, n); const yc = xc.map(fr);
      for (const x of pts) {
        const ve = newtonDiferencasDivididas(xe, ye, x).valor; const vc = newtonDiferencasDivididas(xc, yc, x).valor;
        m1 = Math.max(m1, Math.abs(ve - fr(x))); m2 = Math.max(m2, Math.abs(vc - fr(x)));
        if (x === pts[200] || x === pts[600]) d = Math.max(d, Math.abs(ve - lagrange(xe, ye, x).valor), Math.abs(vc - lagrange(xc, yc, x).valor));
      }
      eq.push(m1); ch.push(m2); dif.push(d);
    }
    saida.append(tabela('Erro máximo de interpolação de 1/(1+25x²) em [−1, 1] (801 pontos de teste)', ['Nós', 'Igualmente espaçados', 'Chebyshev', '|Lagrange − Newton| (2 pontos)'],
      ns.map((n, k) => [String(n), fe(eq[k]), fe(ch[k]), fe(dif[k])]), { primeiraColunaCabecalho: true }));
    grafico('Erro máximo × nós', [
      { nome: 'igualmente espaçados', pontos: ns.map((n, k) => [n, eq[k]]), tipo: 'ambos' }, { nome: 'Chebyshev', pontos: ns.map((n, k) => [n, ch[k]]), tipo: 'ambos' },
    ], { logY: true, descricao: 'Erro máximo de interpolação em função do número de nós, escala log no eixo y.' }, 'Erro máximo × número de nós. Nós igualmente espaçados mostram o fenômeno de Runge; Chebyshev não.');
    saida.append(aviso('nota', 'A coluna Lagrange × Newton compara as duas formas do mesmo polinômio em ponto flutuante. A diferença vem só do arredondamento; este experimento não mostra uma forma sempre mais estável que a outra. O erro grande da forma igualmente espaçada vem do problema (Runge), não de um dos algoritmos.'));
  }

  async function bench() {
    const rep = Math.min(50, Math.max(3, Math.round(numero('lab-rep'))));
    saida.append(h('p', { class: 'nota', role: 'status', id: 'lab-prog', texto: 'Executando em segundo plano (Web Worker)...' }));
    const resultados = await new Promise((resolve, reject) => {
      let w;
      try { w = new Worker(new URL('./lab-worker.js', import.meta.url), { type: 'module' }); } catch (e) { resolve(null); return; }
      w.onmessage = (ev) => { if (ev.data.tipo === 'fim') { w.terminate(); resolve({ via: 'Web Worker', r: ev.data.resultados }); } else if (ev.data.tipo === 'erro') { w.terminate(); resolve(null); } };
      w.onerror = () => { w.terminate(); resolve(null); };
      w.postMessage({ repeticoes: rep });
    });
    let via; let r;
    if (resultados) { via = resultados.via; r = resultados.r; } else { via = 'thread principal (o Worker não iniciou)'; r = executarBench(rep); }
    limpar(saida);
    saida.append(tabela(`Tempo por execução, em ms (${rep} repetições após 2 de aquecimento; executado via ${via})`, ['Caso', 'Mediana', 'Mínimo', 'Máximo'], r.map((x) => [x.nome, x.mediana.toFixed(2), x.min.toFixed(2), x.max.toFixed(2)]), { primeiraColunaCabecalho: true, mono: false }));
    saida.append(tabela('Ambiente e método', ['Item', 'Valor'], [
      ['Navegador', navigator.userAgent], ['Núcleos lógicos', String(navigator.hardwareConcurrency || 'desconhecido')],
      ['Data', new Date().toISOString()], ['Relógio', 'performance.now() (resolução reduzida pelo navegador)'],
      ['Casos', CASOS.length + ' (código em web/ui/bench.js)'], ['Estatística', 'mediana, mínimo e máximo de ' + rep + ' repetições'],
    ], { primeiraColunaCabecalho: true, mono: false }));
    saida.append(aviso('nota', 'Isto mede o seu dispositivo agora. Varia com a carga da máquina, o navegador e o aquecimento do JIT, e não permite concluir qual algoritmo é "mais rápido" em geral. Desempenho é medição; a correção matemática vem dos testes e dos experimentos de precisão.'));
  }
  opcoes();
}

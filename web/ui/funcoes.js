import { h, limpar, tabela, aviso, campo, valor, numero, marcarAoEditar } from './dom.js';
import { textoErro } from './textos.js';
import { desenhar } from './grafico.js';
import { ErroNumerilab, criarFuncao, formatarNumero } from '../numerilab/index.js';

export function montar(raiz) {
  const saida = h('div', { id: 'fun-saida', 'aria-live': 'polite' });
  raiz.append(
    h('header', { class: 'painel-cab' }, h('h2', { texto: 'Visualização de funções' }),
      h('p', { texto: 'Até três funções de x. Pontos onde a função não existe (divisão por zero, raiz de negativo) ficam em branco: o gráfico não liga os dois lados de uma assíntota.' })),
    h('form', { class: 'form', id: 'fun-form', onsubmit: (ev) => { ev.preventDefault(); desenharTudo(); } },
      campo('fun-1', 'f₁(x)', 'sin(x)', { larga: true }), campo('fun-2', 'f₂(x)', 'x/3', { larga: true }), campo('fun-3', 'f₃(x)', '1/x', { larga: true }),
      campo('fun-xmin', 'x mínimo', '-6', { inputmode: 'decimal' }), campo('fun-xmax', 'x máximo', '6', { inputmode: 'decimal' }),
      campo('fun-ymin', 'y mínimo (vazio = automático)', '-4', { inputmode: 'decimal' }), campo('fun-ymax', 'y máximo (vazio = automático)', '4', { inputmode: 'decimal' }),
      h('button', { type: 'submit', class: 'botao', texto: 'Desenhar' })),
    saida);
  marcarAoEditar(document.getElementById('fun-form'), saida);
  function desenharTudo() {
    limpar(saida);
    const xmin = numero('fun-xmin'); const xmax = numero('fun-xmax');
    if (!(xmin < xmax)) { saida.append(aviso('erro', 'x mínimo precisa ser menor que x máximo.')); return; }
    const ymin = numero('fun-ymin'); const ymax = numero('fun-ymax');
    const N = 600; const series = []; const resumo = []; const amostras = [];
    for (const id of ['fun-1', 'fun-2', 'fun-3']) {
      const texto = valor(id).trim();
      if (!texto) continue;
      let fx;
      try { fx = criarFuncao(texto); } catch (e) {
        if (!(e instanceof ErroNumerilab)) throw e;
        saida.append(aviso('erro', `${texto}: ${textoErro(e)}`)); continue;
      }
      let invalidos = 0;
      const pontos = Array.from({ length: N + 1 }, (_, i) => {
        const x = xmin + (xmax - xmin) * i / N;
        try { return [x, fx(x)]; } catch (e) { if (!(e instanceof ErroNumerilab)) throw e; invalidos += 1; return null; }
      });
      series.push({ nome: texto, pontos }); resumo.push([texto, String(N + 1 - invalidos), String(invalidos)]);
      amostras.push(Array.from({ length: 13 }, (_, i) => { const x = xmin + (xmax - xmin) * i / 12; try { return formatarNumero(fx(x), 8, false); } catch { return 'indefinida'; } }));
    }
    if (!series.length) return;
    const canvas = h('canvas', { class: 'grafico alto', width: '720', height: '380' });
    saida.append(h('figure', {}, canvas, h('figcaption', { texto: `Gráfico de ${series.length} função(ões) em [${formatarNumero(xmin, 6, false)}, ${formatarNumero(xmax, 6, false)}], ${N + 1} pontos por curva.` })));
    desenhar(canvas, series, {
      xMin: xmin, xMax: xmax, yMin: Number.isFinite(ymin) ? ymin : undefined, yMax: Number.isFinite(ymax) ? ymax : undefined,
      titulo: 'Funções', descricao: series.map((s) => s.nome).join('; ') + `, para x de ${xmin} a ${xmax}. Valores amostrados na tabela abaixo.`,
    });
    saida.append(tabela('Pontos avaliados e indefinidos', ['Função', 'Pontos válidos', 'Pontos indefinidos'], resumo));
    const xs = Array.from({ length: 13 }, (_, i) => formatarNumero(xmin + (xmax - xmin) * i / 12, 6, false));
    saida.append(h('details', {}, h('summary', { texto: 'Alternativa em tabela: 13 pontos igualmente espaçados' }),
      tabela('Valores amostrados', ['x', ...series.map((s) => s.nome)], xs.map((x, i) => [x, ...amostras.map((a) => a[i])]))));
  }
  desenharTudo();
}

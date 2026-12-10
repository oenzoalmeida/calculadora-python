/** Auxiliares de DOM sem innerHTML: todo texto entra por textContent. */
export function h(tag, attrs = {}, ...filhos) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === false || v === null || v === undefined) continue;
    if (k === 'class') el.className = v;
    else if (k === 'texto') el.textContent = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const f of filhos.flat()) {
    if (f === null || f === undefined || f === false) continue;
    el.append(f.nodeType ? f : document.createTextNode(String(f)));
  }
  return el;
}

export function limpar(el) { while (el.firstChild) el.firstChild.remove(); return el; }

/** Tabela acessível com <caption>, cabeçalhos <th scope> e linhas de strings. */
export function tabela(legenda, cabecalho, linhas, opcoes = {}) {
  const t = h('table', { class: 'tabela' + (opcoes.mono === false ? '' : ' mono') },
    h('caption', { texto: legenda }),
    h('thead', {}, h('tr', {}, cabecalho.map((c) => h('th', { scope: 'col', texto: c })))),
    h('tbody', {}, linhas.map((l) => h('tr', {}, l.map((c, i) => (i === 0 && opcoes.primeiraColunaCabecalho
      ? h('th', { scope: 'row', texto: c }) : h('td', { texto: c })))))));
  return h('div', { class: 'tabela-rolagem', tabindex: '0', role: 'region', 'aria-label': legenda }, t);
}

export function aviso(tipo, texto) {
  return h('p', { class: 'aviso aviso-' + tipo, role: tipo === 'erro' ? 'alert' : 'status' }, texto);
}

export function campo(id, rotulo, valor, opcoes = {}) {
  const input = h(opcoes.area ? 'textarea' : 'input', {
    id, name: id, value: opcoes.area ? null : valor, type: opcoes.area ? null : (opcoes.tipo || 'text'),
    autocomplete: 'off', spellcheck: 'false', inputmode: opcoes.inputmode, rows: opcoes.area ? '2' : null,
    'aria-describedby': opcoes.ajuda ? id + '-ajuda' : null, step: opcoes.step, min: opcoes.min, max: opcoes.max,
    class: opcoes.mono === false ? null : 'mono',
  });
  if (opcoes.area) input.value = valor;
  return h('div', { class: 'campo' + (opcoes.larga ? ' larga' : '') },
    h('label', { for: id, texto: rotulo }), input,
    opcoes.ajuda ? h('small', { id: id + '-ajuda', texto: opcoes.ajuda }) : null);
}

export function selecao(id, rotulo, opcoes, atual) {
  return h('div', { class: 'campo' },
    h('label', { for: id, texto: rotulo }),
    h('select', { id, name: id }, opcoes.map(([v, t]) => h('option', { value: v, selected: v === atual, texto: t }))));
}

export const valor = (id) => document.getElementById(id).value;
export const numero = (id) => {
  const t = valor(id).trim().replace(',', '.');
  return t === '' ? NaN : Number(t);
};

/**
 * Marca o resultado como desatualizado quando qualquer campo do formulário muda.
 * A próxima execução (submit) limpa a marca. Nada some da tela: o usuário vê o
 * resultado antigo esmaecido com o aviso, até executar de novo.
 */
export function marcarAoEditar(form, saida) {
  form.addEventListener('input', () => {
    if (!saida.firstChild || saida.classList.contains('desatualizado')) return;
    saida.classList.add('desatualizado');
    saida.prepend(h('p', { class: 'aviso aviso-aviso aviso-desatualizado', role: 'status', texto: 'Parâmetros alterados: o resultado abaixo ficou desatualizado. Execute novamente.' }));
  });
  form.addEventListener('submit', () => {
    saida.classList.remove('desatualizado');
    const nota = saida.querySelector('.aviso-desatualizado');
    if (nota) nota.remove();
  });
}

import test from 'node:test';
import assert from 'node:assert/strict';
import { criarNavegacao } from '../web/ui/principal.js';
import { tiques } from '../web/ui/grafico.js';

test('tiques limitam o trabalho quando o passo não altera a posição representável', () => {
  const min = 1e15;
  const max = min + 0.125;
  assert.deepEqual(tiques(min, max), [min, max]);
  assert.deepEqual(tiques(0, 10), [0, 2, 4, 6, 8, 10]);
  assert.deepEqual(tiques(10, 0), []);
});

function pagina() {
  const elementos = new Map();
  const documento = {
    activeElement: null,
    createElement: (id) => elemento(id),
    getElementById(id) {
      if (!elementos.has(id)) elementos.set(id, elemento(id));
      return elementos.get(id);
    },
  };
  function elemento(id) {
    return {
      id,
      textContent: id,
      filhos: [],
      setAttribute(nome, valor) { this[nome] = valor; },
      focus() { documento.activeElement = this; },
      replaceChildren(...filhos) { this.filhos = filhos; },
    };
  }
  const localizacao = { hash: '' };
  const historico = { replaceState(_estado, _titulo, hash) { localizacao.hash = hash; } };
  return { documento, localizacao, historico };
}

function pendente() {
  let resolver;
  const promise = new Promise((resolve) => { resolver = resolve; });
  return { promise, resolver };
}

test('uma montagem lenta não toma o foco nem a URL da aba mais recente', async () => {
  const { documento, localizacao, historico } = pagina();
  const cientifica = pendente();
  const algebra = pendente();
  const navegacao = criarNavegacao(documento, localizacao, historico, {
    cientifica: () => cientifica.promise,
    algebra: () => algebra.promise,
  });
  const moldar = { montar(painel) { painel.replaceChildren('carregado'); } };
  const primeira = navegacao('cientifica', true);
  const segunda = navegacao('algebra', true);
  algebra.resolver(moldar);
  await segunda;
  cientifica.resolver(moldar);
  await primeira;
  assert.equal(localizacao.hash, '#algebra');
  assert.equal(documento.title, 'NumeriLab | aba-algebra');
  assert.equal(documento.activeElement.id, 'aba-algebra');
  assert.equal(documento.getElementById('painel-algebra').hidden, false);
  assert.equal(documento.getElementById('painel-cientifica').hidden, true);
  assert.equal(documento.getElementById('aba-algebra')['aria-selected'], 'true');
});

test('uma aba que não carregou exibe aviso e pode ser selecionada novamente', async () => {
  const { documento, localizacao, historico } = pagina();
  let tentativas = 0;
  const navegacao = criarNavegacao(documento, localizacao, historico, {
    cientifica: async () => {
      tentativas += 1;
      if (tentativas === 1) throw new Error('falha simulada');
      return { montar(painel) { painel.replaceChildren('carregado'); } };
    },
  });
  await navegacao('cientifica');
  const painel = documento.getElementById('painel-cientifica');
  assert.equal(painel.filhos[0].role, 'alert');
  await navegacao('cientifica');
  assert.deepEqual(painel.filhos, ['carregado']);
  assert.equal(tentativas, 2);
});

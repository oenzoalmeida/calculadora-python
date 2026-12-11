/** Abas acessíveis (padrão WAI-ARIA tabs): setas, Home, End, hash na URL, módulos carregados sob demanda. */
const ABAS = ['basica', 'cientifica', 'algebra', 'metodos', 'funcoes', 'laboratorio'];
const MODULOS = {
  cientifica: () => import('./cientifica.js'), algebra: () => import('./algebra.js'), metodos: () => import('./metodos.js'),
  funcoes: () => import('./funcoes.js'), laboratorio: () => import('./laboratorio.js'),
};
export function criarNavegacao(documento, localizacao, historico, carregar = MODULOS) {
  const montagens = new Map();
  let selecao = 0;

  return async function ativar(nome, foco = false) {
    if (!ABAS.includes(nome)) nome = 'basica';
    const atual = ++selecao;
    for (const a of ABAS) {
      const aba = documento.getElementById('aba-' + a);
      const painel = documento.getElementById('painel-' + a);
      const sel = a === nome;
      aba.setAttribute('aria-selected', String(sel));
      aba.tabIndex = sel ? 0 : -1;
      painel.hidden = !sel;
    }
    // A navegação pertence ao clique, não ao módulo que terminar de carregar por último.
    const aba = documento.getElementById('aba-' + nome);
    if (foco) aba.focus();
    if (localizacao.hash !== '#' + nome) historico.replaceState(null, '', '#' + nome);
    documento.title = 'NumeriLab | ' + aba.textContent;

    if (nome === 'basica') return;
    const painel = documento.getElementById('painel-' + nome);
    if (!montagens.has(nome)) {
      painel.replaceChildren();
      const montagem = Promise.resolve().then(carregar[nome]).then((mod) => mod.montar(painel));
      montagens.set(nome, montagem);
    }
    const montagem = montagens.get(nome);
    try {
      await montagem;
    } catch {
      if (montagens.get(nome) === montagem) montagens.delete(nome);
      if (atual !== selecao) return;
      const aviso = documento.createElement('p');
      aviso.setAttribute('role', 'alert');
      aviso.textContent = 'Não foi possível abrir este módulo. Selecione a aba novamente ou recarregue a página.';
      painel.replaceChildren(aviso);
    }
  };
}
if (typeof document !== 'undefined') {
  const ativar = criarNavegacao(document, location, history);
  const lista = document.getElementById('abas');
  lista.addEventListener('click', (ev) => {
    const aba = ev.target.closest('[role=tab]');
    if (aba) ativar(aba.id.replace('aba-', ''));
  });
  lista.addEventListener('keydown', (ev) => {
    const atual = ABAS.findIndex((a) => document.getElementById('aba-' + a) === document.activeElement);
    if (atual < 0) return;
    let novo = null;
    if (ev.key === 'ArrowRight') novo = (atual + 1) % ABAS.length;
    else if (ev.key === 'ArrowLeft') novo = (atual + ABAS.length - 1) % ABAS.length;
    else if (ev.key === 'Home') novo = 0;
    else if (ev.key === 'End') novo = ABAS.length - 1;
    if (novo !== null) { ev.preventDefault(); ativar(ABAS[novo], true); }
  });
  window.addEventListener('hashchange', () => ativar(location.hash.slice(1)));
  ativar(location.hash.slice(1));
}

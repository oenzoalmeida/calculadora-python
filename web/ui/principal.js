/** Abas acessíveis (padrão WAI-ARIA tabs): setas, Home, End, hash na URL, módulos carregados sob demanda. */
const ABAS = ['basica', 'cientifica', 'algebra', 'metodos', 'funcoes', 'laboratorio'];
const MODULOS = {
  cientifica: () => import('./cientifica.js'), algebra: () => import('./algebra.js'), metodos: () => import('./metodos.js'),
  funcoes: () => import('./funcoes.js'), laboratorio: () => import('./laboratorio.js'),
};
const montados = new Set(['basica']);

async function ativar(nome, foco = false) {
  if (!ABAS.includes(nome)) nome = 'basica';
  for (const a of ABAS) {
    const aba = document.getElementById('aba-' + a);
    const painel = document.getElementById('painel-' + a);
    const sel = a === nome;
    aba.setAttribute('aria-selected', String(sel));
    aba.tabIndex = sel ? 0 : -1;
    painel.hidden = !sel;
  }
  if (!montados.has(nome)) {
    montados.add(nome);
    const mod = await MODULOS[nome]();
    mod.montar(document.getElementById('painel-' + nome));
  }
  if (foco) document.getElementById('aba-' + nome).focus();
  if (location.hash !== '#' + nome) history.replaceState(null, '', '#' + nome);
  document.title = 'NumeriLab | ' + document.getElementById('aba-' + nome).textContent;
}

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

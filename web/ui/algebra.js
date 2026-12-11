import { h, limpar, tabela, aviso, selecao, campo, valor, numero, marcarAoEditar } from './dom.js';
import { textoErro, textoMotivo, textoAviso, textoMedida } from './textos.js';
import {
  ErroNumerilab, resolverGauss, gaussJordan, gaussSeidel, determinante, inversa,
  somarMatrizes, subtrairMatrizes, multiplicarEscalar, transposta, multiplicarMatrizes,
  matrizVetor, normaVetor, formatarNumero,
} from '../numerilab/index.js';

const f = (v) => formatarNumero(v, 10, false);
const fm = (v) => textoMedida(v, f(v));
const PRESETS = {
  bem: ['Bem condicionado', [[4, -2, 1], [-2, 4, -2], [1, -2, 4]], [11, -16, 17]],
  pivo: ['Exige troca de linhas', [[0, 2, 1], [1, 1, 1], [2, 1, 0]], [4, 6, 3]],
  sing: ['Infinitas soluções', [[1, 2, 3], [4, 5, 6], [7, 8, 9]], [1, 2, 3]],
  inc: ['Incompatível', [[1, 1], [2, 2]], [1, 3]],
  hilbert: ['Hilbert 6×6', Array.from({ length: 6 }, (_, i) => Array.from({ length: 6 }, (__, j) => 1 / (i + j + 1))), [1, 1, 1, 1, 1, 1]],
  dom: ['Diagonal dominante', [[10, -1, 2], [-1, 11, -1], [2, -1, 10]], [6, 25, -11]],
};
const OPERACOES = [
  ['somar', 'Soma: A + B'], ['subtrair', 'Subtração: A − B'], ['multiplicar', 'Multiplicação: A · B'],
  ['escalar', 'Escalar: c · A'], ['transposta', 'Transposta de A'], ['determinante', 'Determinante de A'],
  ['inversa', 'Inversa de A'], ['matriz-vetor', 'A · v (v é a coluna laranja)'], ['norma', 'Norma ‖v‖₂ da coluna laranja'],
];

export function montar(raiz) {
  const grade = h('div', { class: 'matriz', id: 'alg-grade', role: 'group', 'aria-label': 'Matriz A e coluna b' });
  const rotuloA = h('span', { class: 'rotulo-grade', id: 'alg-rotulo-a', texto: 'Matriz A e coluna b (laranja)' });
  const campoA = h('div', { class: 'campo larga', id: 'alg-campo-a' }, rotuloA, grade);
  const gradeB = h('div', { class: 'matriz', id: 'alg-grade-b', role: 'group', 'aria-label': 'Matriz B' });
  const campoB = h('div', { class: 'campo larga', id: 'alg-campo-b' },
    h('span', { class: 'rotulo-grade', texto: 'Matriz B' }), gradeB);
  const saida = h('div', { id: 'alg-saida', 'aria-live': 'polite' });
  const selOp = selecao('alg-op', 'Operação', OPERACOES, 'somar');
  const campoEscalar = campo('alg-escalar', 'Escalar c', '2', { inputmode: 'decimal' });
  const form = h('form', { class: 'form', onsubmit: (ev) => { ev.preventDefault(); resolver(); } },
    selecao('alg-metodo', 'Método', [
      ['gauss', 'Eliminação de Gauss'], ['gauss-jordan', 'Gauss-Jordan (forma reduzida)'],
      ['seidel', 'Gauss-Seidel (iterativo)'], ['matrizes', 'Operações com matrizes'],
    ], 'gauss'),
    selecao('alg-preset', 'Exemplo', Object.entries(PRESETS).map(([k, v]) => [k, v[0]]), 'bem'),
    h('button', { type: 'button', class: 'botao secundario', texto: 'Carregar exemplo', onclick: () => carregar(valor('alg-preset')) }),
    selOp, campoEscalar,
    h('p', { class: 'nota larga', id: 'alg-nota-grade', texto: 'Edite os números ou escolha um exemplo (2 a 6 linhas nesta interface; o núcleo aceita até 50). A coluna laranja é b em A x = b, ou o vetor v nas operações com vetor.' }),
    campoA, campoB,
    h('button', { type: 'submit', class: 'botao', texto: 'Resolver' }));
  raiz.append(
    h('header', { class: 'painel-cab' }, h('h2', { texto: 'Álgebra linear' }),
      h('p', { texto: 'Sistemas A x = b por eliminação de Gauss, Gauss-Jordan (forma escalonada reduzida) ou Gauss-Seidel, com classificação, resíduo e condicionamento. Também soma, subtração, multiplicação, escalar, transposta, determinante, inversa e operações com vetores.' })),
    form, saida);
  marcarAoEditar(form, saida);
  document.getElementById('alg-metodo').addEventListener('change', acomodarMetodo);
  document.getElementById('alg-op').addEventListener('change', acomodarOperacao);
  let m = 3; let n = 3;

  const OPS_COM_B = ['somar', 'subtrair', 'multiplicar'];
  const ROTULOS_OP = {
    somar: 'Matriz A (parcela)', subtrair: 'Matriz A (primeira parcela)', multiplicar: 'Matriz A (fator)',
    escalar: 'Matriz A', transposta: 'Matriz A', determinante: 'Matriz A', inversa: 'Matriz A',
    'matriz-vetor': 'Matriz A e vetor v (coluna laranja)', norma: 'Vetor v',
  };

  // Mostra só os operandos da operação escolhida: B entra nas operações de duas
  // matrizes, o escalar c só em c·A, e a coluna laranja (v) só nas operações com vetor.
  function acomodarOperacao() {
    const op = valor('alg-op');
    const usaVetor = op === 'matriz-vetor' || op === 'norma';
    campoB.hidden = !OPS_COM_B.includes(op);
    campoEscalar.hidden = op !== 'escalar';
    grade.classList.toggle('sem-vetor', !usaVetor);
    grade.classList.toggle('so-vetor', op === 'norma');
    grade.style.setProperty('--colunas', String(op === 'norma' ? 1 : usaVetor ? n + 1 : n));
    rotuloA.textContent = ROTULOS_OP[op] || 'Matriz A';
    grade.setAttribute('aria-label', ROTULOS_OP[op] || 'Matriz A');
  }

  function acomodarMetodo() {
    const matrizes = valor('alg-metodo') === 'matrizes';
    selOp.hidden = !matrizes;
    document.getElementById('alg-nota-grade').hidden = matrizes;
    if (matrizes) {
      acomodarOperacao();
    } else {
      campoEscalar.hidden = true;
      campoB.hidden = true;
      grade.classList.remove('sem-vetor', 'so-vetor');
      grade.style.setProperty('--colunas', String(n + 1));
      rotuloA.textContent = 'Matriz A e coluna b (laranja)';
      grade.setAttribute('aria-label', 'Matriz A e coluna b');
    }
  }

  function preencherGrade(g, M2, rotuloA, rotuloB) {
    limpar(g);
    const linhas = M2.length; const colunas = M2[0].length;
    g.style.setProperty('--colunas', String(colunas));
    for (let i = 0; i < linhas; i += 1) {
      for (let j = 0; j < colunas; j += 1) {
        g.append(h('input', {
          class: 'mono celula', type: 'text', inputmode: 'decimal', autocomplete: 'off',
          value: String(M2[i][j]), 'data-i': String(i), 'data-j': String(j),
          'aria-label': `${rotuloA}, linha ${i + 1}, coluna ${j + 1}`,
        }));
      }
    }
    if (rotuloB) g.setAttribute('aria-label', rotuloB);
  }

  function carregar(chave) {
    const [, A, b] = PRESETS[chave];
    m = A.length; n = A[0].length;
    limpar(grade);
    grade.style.setProperty('--colunas', String(n + 1));
    for (let i = 0; i < m; i += 1) {
      for (let j = 0; j <= n; j += 1) {
        const v = j < n ? A[i][j] : b[i];
        grade.append(h('input', {
          class: 'mono celula' + (j === n ? ' termo' : ''), type: 'text', inputmode: 'decimal', autocomplete: 'off',
          value: String(v), 'data-i': String(i), 'data-j': String(j),
          'aria-label': j < n ? `A, linha ${i + 1}, coluna ${j + 1}` : `coluna laranja (b ou v), linha ${i + 1}`,
        }));
      }
    }
    preencherGrade(gradeB, Array.from({ length: m }, (_, i) => Array.from({ length: n }, (__, j) => (i === j ? 1 : 0))), 'B', 'Matriz B');
    acomodarMetodo();
    resolver();
  }

  const lerGrade = (g, linhas, colunas) => {
    const M2 = Array.from({ length: linhas }, () => new Array(colunas).fill(0));
    for (const el of g.querySelectorAll('input')) {
      const i = Number(el.dataset.i); const j = Number(el.dataset.j);
      if (i < linhas && j < colunas) M2[i][j] = Number(el.value.trim().replace(',', '.'));
    }
    return M2;
  };
  function ler() {
    const tudo = lerGrade(grade, m, n + 1);
    return [tudo.map((l) => l.slice(0, n)), tudo.map((l) => l[n])];
  }

  function resolver() {
    limpar(saida);
    saida.classList.remove('desatualizado');
    const metodo = valor('alg-metodo');
    try {
      if (metodo === 'matrizes') mostrarMatrizes();
      else {
        const [A, b] = ler();
        if (metodo === 'gauss') mostrarGauss(A, b);
        else if (metodo === 'gauss-jordan') mostrarGaussJordan(A, b);
        else mostrarSeidel(A, b);
      }
    } catch (e) {
      if (!(e instanceof ErroNumerilab)) throw e;
      saida.append(aviso('erro', textoErro(e)));
    }
  }

  function tabelaMatriz(legenda, M2) {
    return tabela(legenda, ['', ...M2[0].map((_, j) => `coluna ${j + 1}`)],
      M2.map((l, i) => [`linha ${i + 1}`, ...l.map(f)]), { primeiraColunaCabecalho: true });
  }
  function tabelaVetor(legenda, v, prefixo = 'v') {
    return tabela(legenda, ['Componente', 'Valor'], v.map((x, i) => [`${prefixo}${i + 1}`, f(x)]), { primeiraColunaCabecalho: true });
  }
  function mostrarAvisos(r) { for (const a of r.avisos) saida.append(aviso('aviso', textoAviso(a))); }

  function mostrarMatrizes() {
    const [A, v] = ler();
    const op = valor('alg-op');
    if (op === 'somar' || op === 'subtrair' || op === 'multiplicar') {
      const B = lerGrade(gradeB, m, n);
      const r = op === 'somar' ? somarMatrizes(A, B) : op === 'subtrair' ? subtrairMatrizes(A, B) : multiplicarMatrizes(A, B);
      const simb = op === 'somar' ? 'A + B' : op === 'subtrair' ? 'A − B' : 'A · B';
      saida.append(h('p', { class: 'resultado-grande' }, h('span', { class: 'rotulo', texto: 'Resultado' }), `${simb} calculada`));
      saida.append(tabelaMatriz(simb, r));
      if (op === 'multiplicar') saida.append(aviso('nota', 'Cada elemento é uma soma de produtos em ponto flutuante: o arredondamento depende da ordem das somas, e o resultado pode diferir do exato já nas últimas casas.'));
      return;
    }
    if (op === 'escalar') {
      const c = numero('alg-escalar');
      saida.append(h('p', { class: 'resultado-grande' }, h('span', { class: 'rotulo', texto: 'Resultado' }), `${f(c)} · A calculada`));
      saida.append(tabelaMatriz(`${f(c)} · A`, multiplicarEscalar(A, c)));
      return;
    }
    if (op === 'transposta') {
      saida.append(h('p', { class: 'resultado-grande' }, h('span', { class: 'rotulo', texto: 'Resultado' }), 'Transposta de A'));
      saida.append(tabelaMatriz('Aᵀ (troca de linhas por colunas, exata)', transposta(A)));
      return;
    }
    if (op === 'determinante') {
      const d = determinante(A);
      saida.append(h('p', { class: 'resultado-grande mono' }, h('span', { class: 'rotulo', texto: 'det(A)' }), f(d)));
      saida.append(aviso('nota', 'Calculado por eliminação com pivoteamento parcial: O(n³) em vez do O(n!) da definição por permutações. Um determinante muito pequeno não prova que a matriz é singular: depende da escala dos coeficientes.'));
      return;
    }
    if (op === 'inversa') {
      const r = inversa(A);
      saida.append(h('p', { class: 'resultado-grande' }, h('span', { class: 'rotulo', texto: 'Resultado' }), 'Inversa calculada por Gauss-Jordan'));
      saida.append(tabelaMatriz('A⁻¹', r.inversa));
      saida.append(tabela('Diagnóstico da inversa', ['Grandeza', 'Valor'], [
        ['Resíduo ‖A·A⁻¹ − I‖∞', fm(r.residuo_inf)],
        ['Condição (norma ∞)', f(r.condicao_inf) + ` (perde cerca de ${Math.max(0, Math.round(Math.log10(r.condicao_inf)))} dígitos)`],
        ['det(A)', f(r.determinante)],
      ], { primeiraColunaCabecalho: true }));
      mostrarAvisos(r);
      return;
    }
    if (op === 'matriz-vetor') {
      saida.append(h('p', { class: 'resultado-grande' }, h('span', { class: 'rotulo', texto: 'Resultado' }), 'A · v calculado'));
      saida.append(tabelaVetor('A · v', matrizVetor(A, v), '(A·v)'));
      return;
    }
    const nr = normaVetor(v, 2);
    saida.append(h('p', { class: 'resultado-grande mono' }, h('span', { class: 'rotulo', texto: '‖v‖₂' }), f(nr)));
    saida.append(aviso('nota', 'Norma euclidiana com soma compensada. Outras normas (1, ∞) estão no núcleo; aqui se mostra a mais comum.'));
  }

  function mostrarGauss(A, b) {
    const r = resolverGauss(A, b);
    const rotulos = { determinado: 'Sistema possível e determinado', indeterminado: 'Sistema possível e indeterminado', incompativel: 'Sistema impossível (incompatível)' };
    saida.append(h('p', { class: 'resultado-grande' }, h('span', { class: 'rotulo', texto: 'Classificação' }), rotulos[r.classificacao]));
    const linhas = [['Posto de A', String(r.posto)], ['Graus de liberdade', String(r.graus_de_liberdade)], ['Tolerância de pivô', f(r.tolerancia)]];
    if (r.determinante !== null) linhas.push(['Determinante', f(r.determinante)]);
    if (r.condicao_inf !== null) linhas.push(['Condição (norma ∞)', f(r.condicao_inf) + ` (perde cerca de ${Math.max(0, Math.round(Math.log10(r.condicao_inf)))} dígitos)`]);
    if (r.residuo_inf !== null) linhas.push(['Resíduo ‖b − Ax‖∞', fm(r.residuo_inf)], ['Resíduo relativo', fm(r.residuo_relativo)]);
    saida.append(tabela('Diagnóstico', ['Grandeza', 'Valor'], linhas, { primeiraColunaCabecalho: true }));
    if (r.solucao) saida.append(tabela(r.classificacao === 'indeterminado' ? 'Uma solução particular (variáveis livres = 0)' : 'Solução', ['Variável', 'Valor'], r.solucao.map((v, i) => [`x${i + 1}`, f(v)]), { primeiraColunaCabecalho: true }));
    mostrarAvisos(r);
    if (r.condicao_inf !== null) saida.append(aviso('nota', 'Resíduo pequeno não garante erro pequeno: o erro relativo na solução pode chegar a cerca de condição × 1,1e-16.'));
    if (r.etapas.length) {
      const d = h('details', {}, h('summary', { texto: `Etapas da eliminação (${r.etapas.length})` }));
      r.etapas.forEach((e, k) => d.append(tabela(`Etapa ${k + 1}: pivô ${f(e.pivo)} na coluna ${e.coluna + 1}${e.troca_com !== k ? ' (houve troca de linhas)' : ''}`,
        [...Array.from({ length: n }, (_, j) => `x${j + 1}`), 'b'], e.matriz.map((l) => l.map(f)))));
      saida.append(d);
    }
  }

  function mostrarGaussJordan(A, b) {
    const r = gaussJordan(A, b);
    const rotulos = { determinado: 'Sistema possível e determinado', indeterminado: 'Sistema possível e indeterminado', incompativel: 'Sistema impossível (incompatível)' };
    saida.append(h('p', { class: 'resultado-grande' }, h('span', { class: 'rotulo', texto: 'Classificação' }), rotulos[r.classificacao]));
    const linhas = [['Posto de A', String(r.posto)], ['Graus de liberdade', String(r.graus_de_liberdade)], ['Tolerância de pivô', f(r.tolerancia)]];
    if (r.residuo_inf !== null) linhas.push(['Resíduo ‖b − Ax‖∞', fm(r.residuo_inf)], ['Resíduo relativo', fm(r.residuo_relativo)]);
    saida.append(tabela('Diagnóstico', ['Grandeza', 'Valor'], linhas, { primeiraColunaCabecalho: true }));
    if (r.solucao) saida.append(tabela(r.classificacao === 'indeterminado' ? 'Uma solução particular (variáveis livres = 0)' : 'Solução', ['Variável', 'Valor'], r.solucao.map((v, i) => [`x${i + 1}`, f(v)]), { primeiraColunaCabecalho: true }));
    mostrarAvisos(r);
    saida.append(aviso('nota', 'Gauss-Jordan reduz [A | b] até a forma escalonada reduzida: cada pivô é 1 e é o único valor não nulo da coluna. O resultado é o mesmo da eliminação de Gauss, por um caminho mais longo (útil para ler soluções gerais).'));
    if (r.etapas.length) {
      const d = h('details', {}, h('summary', { texto: `Etapas da redução (${r.etapas.length})` }));
      r.etapas.forEach((e, k) => d.append(tabela(`Etapa ${k + 1}: pivô ${f(e.pivo)} na coluna ${e.coluna + 1}${e.troca_com !== k ? ' (houve troca de linhas)' : ''}`,
        [...Array.from({ length: n }, (_, j) => `x${j + 1}`), 'b'], e.matriz.map((l) => l.map(f)))));
      saida.append(d);
    }
  }

  function mostrarSeidel(A, b) {
    const r = gaussSeidel(A, b);
    saida.append(h('p', { class: 'resultado-grande' }, h('span', { class: 'rotulo', texto: 'Resultado' }), r.convergiu ? `Convergiu em ${r.n_iteracoes} iterações` : 'Não convergiu no limite de iterações'));
    saida.append(tabela('Diagnóstico', ['Grandeza', 'Valor'], [
      ['Diagonal estritamente dominante', r.diagonal_dominante ? 'sim (convergência garantida)' : 'não (convergência não garantida)'],
      ['Resíduo ‖b − Ax‖∞', fm(r.residuo_inf)], ['Motivo de parada', textoMotivo(r.motivo)]], { primeiraColunaCabecalho: true }));
    saida.append(tabela('Solução', ['Variável', 'Valor'], r.solucao.map((v, i) => [`x${i + 1}`, f(v)]), { primeiraColunaCabecalho: true }));
    mostrarAvisos(r);
    const mostrar = r.iteracoes.slice(0, 15);
    saida.append(tabela(`Iterações (primeiras ${mostrar.length} de ${r.n_iteracoes})`, ['k', 'x', 'Passo ‖Δx‖∞', 'Resíduo ‖b − Ax‖∞'],
      mostrar.map((l) => [String(l.k), l.x.map(f).join('; '), fm(l.erro), fm(l.residuo)])));
  }
  carregar('bem');
}

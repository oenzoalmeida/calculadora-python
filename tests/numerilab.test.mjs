// Executa a tabela compartilhada tests/casos-numerilab.json na versão JavaScript.
// A mesma tabela roda em tests/test_numerilab_tabelas.py. As referências são de mpmath.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  ErroNumerilab, CATEGORIAS, avaliarExpressao, bissecao, criarFuncao, derivadaNumerica, determinante,
  distanciaUlp, falsaPosicao, formatarNumero, gaussJordan, gaussSeidel, inversa, lagrange,
  matrizVetor, multiplicarEscalar, multiplicarMatrizes, newton, newtonDiferencasDivididas,
  normaVetor, produtoEscalar, resolverGauss, secante, simpson, somarMatrizes, subtrairMatrizes,
  transposta, trapezios,
} from '../web/numerilab/index.js';

const T = JSON.parse(readFileSync(new URL('./casos-numerilab.json', import.meta.url), 'utf8'));
const normaInf = (v) => Math.max(...v.map(Math.abs));

test('categorias de erro iguais às do Python', () => assert.deepEqual(T.categorias_erro, CATEGORIAS));

test('expressões contra mpmath (tolerância em ULP)', () => {
  for (const c of T.expressoes) {
    const r = avaliarExpressao(c.expr, c.vars);
    assert.ok(distanciaUlp(r.valor, c.esperado) <= c.ulp, `${c.expr}: ${r.valor} vs ${c.esperado}`);
  }
});

test('expressões inválidas dão o código certo', () => {
  for (const c of T.expressoes_erro) {
    assert.throws(() => avaliarExpressao(c.expr, { x: 1 }), (e) => e instanceof ErroNumerilab && e.codigo === c.codigo,
      `${c.expr.slice(0, 40)} deveria dar ${c.codigo}`);
  }
});

test('avisos de underflow', () => {
  for (const c of T.expressoes_avisos) {
    const r = avaliarExpressao(c.expr);
    assert.deepEqual(r.avisos, c.avisos, c.expr);
    assert.equal(r.valor, c.valor, c.expr);
  }
});

function rodarRaiz(c) {
  const f = criarFuncao(c.expr);
  const p = c.params;
  if (c.metodo === 'bissecao') return bissecao(f, p.a, p.b, c.tol);
  if (c.metodo === 'falsa-posicao') return falsaPosicao(f, p.a, p.b, c.tol);
  if (c.metodo === 'newton') return newton(f, p.x0, criarFuncao(p.df), c.tol);
  return secante(f, p.x0, p.x1, c.tol);
}

test('raízes', () => {
  for (const c of T.raizes) {
    const r = rodarRaiz(c);
    if (c.motivos) {
      assert.ok(c.motivos.includes(r.motivo), `${c.metodo} ${c.expr}: ${r.motivo}`);
      assert.equal(r.convergiu, r.motivo !== "residuo-zero");
    } else assert.equal(r.convergiu, c.convergiu ?? true, `${c.metodo} ${c.expr}`);
    if (c.motivo) assert.equal(r.motivo, c.motivo, `${c.metodo} ${c.expr}`);
    if (r.motivo.startsWith('residuo-zero')) assert.ok(r.avisos.includes('residuo-zero-nao-e-convergencia'), `${c.metodo} ${c.expr}`);
    assert.ok(Math.abs(r.raiz - c.ref) <= 10 * c.tol * Math.max(1, Math.abs(c.ref)), `${c.metodo} ${c.expr}`);
  }
});

test('raízes: erros', () => {
  for (const c of T.raizes_erro) {
    const f = criarFuncao(c.expr);
    const p = c.params;
    assert.throws(() => {
      if (c.metodo === 'bissecao') bissecao(f, p.a, p.b);
      else if (c.metodo === 'falsa-posicao') falsaPosicao(f, p.a, p.b);
      else if (c.metodo === 'newton') newton(f, p.x0, criarFuncao(p.df));
      else secante(f, p.x0, p.x1);
    }, (e) => e instanceof ErroNumerilab && e.codigo === c.codigo, `${c.metodo} ${c.expr}`);
  }
});

test('integração contra a regra em precisão alta', () => {
  for (const c of T.integracao) {
    const f = criarFuncao(c.expr);
    const fn = c.metodo === 'trapezios' ? trapezios : simpson;
    const v = fn(f, c.a, c.b, c.n).valor;
    assert.ok(Math.abs(v - c.regra_mp) <= 1e-13 * Math.max(1, Math.abs(c.regra_mp)), `${c.metodo} ${c.expr}`);
  }
});

test('interpolação contra mpmath', () => {
  for (const c of T.interpolacao) {
    for (const fn of [lagrange, newtonDiferencasDivididas]) {
      const v = fn(c.xs, c.ys, c.x).valor;
      assert.ok(Math.abs(v - c.ref) <= 1e-12 * Math.max(1, Math.abs(c.ref)), fn.name);
    }
  }
});

test('sistemas lineares', () => {
  for (const c of T.sistemas) {
    const r = resolverGauss(c.A, c.b);
    assert.equal(r.classificacao, c.classificacao);
    if (c.classificacao === 'determinado') {
      const rtol = c.mal_condicionado ? 1e-3 : 1e-13;
      const erro = normaInf(r.solucao.map((v, i) => v - c.solucao[i]));
      assert.ok(erro <= rtol * normaInf(c.solucao));
      if (c.mal_condicionado) assert.ok(r.avisos.includes('mal-condicionada'));
    }
  }
});

test('Gauss-Seidel', () => {
  for (const c of T.gauss_seidel) {
    if (c.convergiu) {
      const r = gaussSeidel(c.A, c.b);
      assert.equal(r.convergiu, true);
      assert.ok(normaInf(r.solucao.map((v, i) => v - c.solucao[i])) <= 1e-8);
    } else {
      try {
        assert.equal(gaussSeidel(c.A, c.b).convergiu, false);
      } catch (e) {
        assert.ok(e instanceof ErroNumerilab && e.codigo === 'divergencia');
      }
    }
  }
});

test('Gauss-Jordan nas mesmas tabelas da eliminação', () => {
  for (const c of T.sistemas) {
    const r = gaussJordan(c.A, c.b);
    assert.equal(r.classificacao, c.classificacao, `classificação ${JSON.stringify(c.A)}`);
    if (c.classificacao === 'determinado') {
      const rtol = c.mal_condicionado ? 1e-3 : 1e-13;
      assert.ok(normaInf(r.solucao.map((v, i) => v - c.solucao[i])) <= rtol * normaInf(c.solucao));
      assert.ok(r.residuo_relativo <= 1e-12);
    }
  }
});

test('derivação numérica contra mpmath', () => {
  for (const c of T.derivacao) {
    const r = derivadaNumerica(criarFuncao(c.expr), c.x, c.metodo);
    assert.ok(Math.abs(r.valor - c.ref) <= c.folga * Math.max(1, Math.abs(c.ref)), `${c.expr} ${c.metodo}`);
    if (c.metodo === 'central') assert.notEqual(r.erro_estimado, null);
  }
});

test('operações com matrizes', () => {
  for (const c of T.matrizes) {
    let r;
    if (c.op === 'somar') r = somarMatrizes(c.A, c.B);
    else if (c.op === 'subtrair') r = subtrairMatrizes(c.A, c.B);
    else if (c.op === 'multiplicar') r = multiplicarMatrizes(c.A, c.B);
    else if (c.op === 'escalar') r = multiplicarEscalar(c.A, c.c);
    else if (c.op === 'transposta') r = transposta(c.A);
    else if (c.op === 'matriz-vetor') r = matrizVetor(c.A, c.v);
    else if (c.op === 'produto-escalar') { assert.ok(Math.abs(produtoEscalar(c.u, c.v) - c.ref) <= 1e-13); continue; }
    else if (c.op === 'norma') { assert.ok(Math.abs(normaVetor(c.v) - c.ref) <= 1e-13); continue; }
    else if (c.op === 'determinante') { assert.ok(Math.abs(determinante(c.A) - c.ref) <= 1e-12 * Math.max(1, Math.abs(c.ref))); continue; }
    else r = inversa(c.A).inversa;
    const erro = Array.isArray(c.ref[0])
      ? Math.max(...c.ref.map((l, i) => Math.max(...l.map((v, j) => Math.abs(r[i][j] - v)))))
      : normaInf(c.ref.map((v, i) => r[i] - v));
    assert.ok(erro <= 1e-12, `${c.op} erro ${erro}`);
  }
});

test('formatação', () => {
  for (const c of T.formatacao) assert.equal(formatarNumero(c.x, c.digitos), c.esperado, `${c.x}/${c.digitos}`);
});

test('distância em ULP', () => {
  for (const c of T.ulp) assert.equal(distanciaUlp(c.a, c.b), c.ulp, `${c.a} ${c.b}`);
});

test('fuzz: 300 expressões aleatórias contra mpmath', () => {
  for (const c of T.fuzz_expressoes) {
    const v = avaliarExpressao(c.expr, { x: c.x }).valor;
    assert.ok(Math.abs(v - c.ref) <= 1e-12 * c.escala, c.expr);
  }
});

test('classificação preservada sob mudança de escala', () => {
  for (const s of [1e-100, 1, 1e100]) {
    assert.equal(resolverGauss([[s], [s]], [s, 2*s]).classificacao, 'incompativel');
  }
  assert.equal(resolverGauss([[0]], [0]).classificacao, 'indeterminado');
  assert.equal(resolverGauss([[0]], [1]).classificacao, 'incompativel');
});

test('rejeita resultados não finitos de quadratura e interpolação', () => {
  const naoFinito = (e) => e instanceof ErroNumerilab && e.codigo === 'nao-finito';
  for (const metodo of [trapezios, simpson]) assert.throws(() => metodo(() => 1e308, 0, 2, 2), naoFinito);
  for (const metodo of [lagrange, newtonDiferencasDivididas]) assert.throws(() => metodo([0, 1], [-1e308, 1e308], 2), naoFinito);
});

test('resíduo zero em ponto flutuante não é raiz exata (subfluxo)', () => {
  // (x - 0.1) * 1e-320 subflui para 0.0 a mais de 2e-4 da raiz: f === 0 em double
  // num ponto que não é a raiz matemática. O motivo não declara exatidão e o erro
  // estimado não é zerado. Espelha test_residuo_zero_flutuante_nao_e_raiz_exata.
  const f = criarFuncao('(x-0.1)*1e-320');
  const r = bissecao(f, 0, 1, 1e-13, 200);
  assert.equal(r.motivo, 'residuo-zero');
  assert.equal(r.convergiu, false);  // AUD-NL-01: encerramento por resíduo nulo não é convergência
  assert.ok(r.avisos.includes('residuo-zero-nao-e-convergencia'));
  assert.equal(r.residuo, 0);
  assert.ok(r.erro_estimado > 0);
  assert.ok(Math.abs(r.raiz - 0.1) > 1e-6);
  const r2 = falsaPosicao(f, 0, 1, 1e-13, 300);
  assert.equal(r2.motivo, 'residuo-zero');
  assert.equal(r2.convergiu, false);
  assert.ok(r2.avisos.includes('residuo-zero-nao-e-convergencia'));
  assert.ok(r2.erro_estimado > 0);
  const r3 = bissecao(criarFuncao('x*1e-320'), 0, 1);
  assert.equal(r3.motivo, 'residuo-zero-no-extremo');
  assert.equal(r3.convergiu, false);
  assert.ok(r3.avisos.includes('residuo-zero-nao-e-convergencia'));
  assert.equal(r3.erro_estimado, null);
});

test('AUD-NL-01: reprodução exata do caso da auditoria', () => {
  // Espelha test_aud_nl_01_reproducao_exata_do_caso_da_auditoria.
  const r = bissecao(criarFuncao('(x-0.1)*1e-320'), -1, 1, 1e-10);
  assert.equal(r.raiz, 0.10009765625);
  assert.equal(r.residuo, 0);
  assert.equal(r.erro_estimado, 0.00048828125);
  assert.equal(r.convergiu, false);
  assert.equal(r.motivo, 'residuo-zero');
  assert.ok(r.avisos.includes('residuo-zero-nao-e-convergencia'));
});

test('estagnação pela precisão não é convergência', () => {
  // Espelha test_estagnacao_pela_precisao_nao_e_convergencia.
  const s2 = Math.sqrt(2);
  const ulp = 2.220446049250313e-16;
  const a = s2 - ulp; const b = s2 + 2 * ulp;
  for (const metodo of [bissecao, falsaPosicao]) {
    const r = metodo((x) => x * x - 2, a, b, 1e-20);
    assert.equal(r.convergiu, false);
    assert.equal(r.motivo, 'estagnacao');
    assert.ok(r.avisos.includes('estagnacao-precisao'));
  }
  const r = secante((x) => x * x - 2, 1, 2, 1e-16);
  assert.equal(r.convergiu, false);
  assert.equal(r.motivo, 'estagnacao');
  assert.ok(r.avisos.includes('estagnacao-precisao'));
});

test('AUD-NL-02: passo não representável é rejeitado; cancelamento é diagnosticado', () => {
  // Espelha test_aud_nl_02_*. Na v3 derivadaNumerica(x => x, 1, 'central', 1e-20)
  // devolvia 0 com erro 0 e sem aviso; o valor correto é 1.
  for (const metodo of ['central', 'progressiva', 'regressiva']) {
    assert.throws(() => derivadaNumerica((x) => x, 1, metodo, 1e-20),
      (e) => e instanceof ErroNumerilab && e.codigo === 'passo-nao-representavel');
  }
  const ok = derivadaNumerica((x) => x, 1, 'central', 1e-8);
  assert.ok(Math.abs(ok.valor - 1) < 1e-6);
  assert.notEqual(ok.erro_estimado, null);
  const cancel = derivadaNumerica((x) => 1e16 + x, 1, 'central', 1e-8);
  assert.ok(cancel.avisos.includes('cancelamento-numerico'));
  // Richardson: devolve a refinada D(h/2) e erro_estimado = |D(h/2) - D(h)| / 3.
  const h = 1e-4;
  const dH = (Math.sin(1 + h) - Math.sin(1 - h)) / ((1 + h) - (1 - h));
  const dH2 = (Math.sin(1 + h / 2) - Math.sin(1 - h / 2)) / ((1 + h / 2) - (1 - h / 2));
  const r = derivadaNumerica(Math.sin, 1, 'central', h);
  assert.equal(r.valor, dH2);
  assert.equal(r.erro_estimado, Math.abs(dH2 - dH) / 3);
});

test('falsa posição (Illinois) não trava em função desbalanceada', () => {
  const r = falsaPosicao((x) => x ** 10 - 1, 0, 2, 1e-12);
  assert.equal(r.convergiu, true);
  assert.ok(r.n_iteracoes <= 60);
  assert.ok(Math.abs(r.raiz - 1) <= 1e-9);
});

test('derivação: central mais precisa que unilateral; Richardson com a magnitude do erro', () => {
  const c = derivadaNumerica(Math.sin, 1.0, 'central');
  const p = derivadaNumerica(Math.sin, 1.0, 'progressiva');
  assert.ok(Math.abs(c.valor - Math.cos(1)) < Math.abs(p.valor - Math.cos(1)));
  const r = derivadaNumerica((x) => x ** 3 - 2 * x, 2.0, 'central');
  const erroReal = Math.abs(r.valor - 10);
  if (erroReal > 0 && r.erro_estimado > 0) assert.ok(r.erro_estimado / erroReal <= 100);
  assert.throws(() => derivadaNumerica(Math.sin, 1, 'diagonal'), ErroNumerilab);
  assert.throws(() => derivadaNumerica(Math.sin, 1, 'central', 0), ErroNumerilab);
});

test('inversa: singular recusada com código próprio; resíduo da inversa pequeno', () => {
  assert.throws(() => inversa([[1, 2], [2, 4]]), (e) => e instanceof ErroNumerilab && e.codigo === 'singular' && e.categoria === 'aplicabilidade');
  const r = inversa([[4, -2, 1], [-2, 4, -2], [1, -2, 4]]);
  assert.ok(r.residuo_inf <= 1e-13);
  assert.deepEqual(r.avisos, []);
  assert.equal(determinante([[1, 2], [2, 4]]), 0);
  assert.deepEqual(transposta(transposta([[1, 2, 3], [4, 5, 6]])), [[1, 2, 3], [4, 5, 6]]);
});

test('Gauss-Jordan concorda com a eliminação de Gauss', () => {
  const A = [[0, 2, 1], [1, 1, 1], [2, 1, 0]];
  const b = [4, 6, 3];
  const rg = resolverGauss(A, b);
  const rj = gaussJordan(A, b);
  assert.equal(rg.classificacao, rj.classificacao);
  assert.ok(normaInf(rg.solucao.map((v, i) => v - rj.solucao[i])) <= 1e-13);
  assert.ok(rj.residuo_relativo <= 1e-14);
});

test('refinamento colapsado e distância extrema', () => {
  const r = derivadaNumerica((x) => x, 1, 'central', Number.EPSILON);
  assert.equal(r.valor, 1);
  assert.equal(r.erro_estimado, null);
  assert.ok(r.avisos.includes('refinamento-indisponivel'));
  assert.throws(() => derivadaNumerica(() => 1, 0, 'central', 1e308), (e) => e.codigo === 'nao-finito');
  const n = newton((x) => (x - 1) * 1e-100, 1 + Number.EPSILON, () => 1e-92);
  assert.equal(n.motivo, 'estagnacao');
  assert.equal(n.convergiu, false);
});

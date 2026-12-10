"""Testes do núcleo NumeriLab: unitários, casos analíticos, extremos, regressão,
propriedades e ordem de convergência. Não importa tkinter (o núcleo é independente da interface)."""

import ast
import math
import subprocess
import sys
import unittest
from pathlib import Path

from hypothesis import given, settings, strategies as st

from numerilab import (
    ErroNumerilab, avaliar_expressao, bissecao, compilar, comparar, criar_funcao, derivada_numerica,
    determinante, distancia_ulp, etapas, falsa_posicao, formatar_numero, gauss_jordan, gauss_seidel,
    inversa, lagrange, newton, newton_diferencas_divididas, nos_chebyshev, nos_igualmente_espacados,
    ordem_observada, para_texto, resolver_gauss, secante, simpson, tokenizar, transposta, trapezios,
)

RAIZ = Path(__file__).resolve().parent.parent


def v(texto, **vars_):
    return avaliar_expressao(texto, vars_)["valor"]


def codigo(fn, *a, **k):
    with unittest.TestCase().assertRaises(ErroNumerilab) as ctx:
        fn(*a, **k)
    return ctx.exception.codigo


class IndependenciaTests(unittest.TestCase):
    def test_nucleo_nao_importa_interface(self):
        # A descoberta da suíte completa já importa a calculadora legada.
        subprocess.run([sys.executable, "-c", "import numerilab, sys; "
                        "assert 'tkinter' not in sys.modules and 'main' not in sys.modules"],
                       cwd=RAIZ, check=True)

    def test_nenhuma_execucao_dinamica_no_codigo(self):
        proibidos = {"eval", "exec", "compile", "__import__"}
        for arq in (RAIZ / "numerilab").glob("*.py"):
            arvore = ast.parse(arq.read_text("utf-8"))
            for no in ast.walk(arvore):
                if isinstance(no, ast.Call) and isinstance(no.func, ast.Name):
                    self.assertNotIn(no.func.id, proibidos, f"{arq.name}:{no.lineno}")
        for arq in (RAIZ / "web" / "numerilab").glob("*.js"):
            texto = arq.read_text("utf-8")
            for proibido in ("eval(", "new Function", "Function(", "setTimeout(\"", "setTimeout('"):
                self.assertNotIn(proibido, texto, arq.name)


class ParserTests(unittest.TestCase):
    def test_semantica_documentada(self):
        self.assertEqual(v("-2^2"), -4)
        self.assertEqual(v("2^3^2"), 512)
        self.assertEqual(v("(-2)^2"), 4)
        self.assertEqual(v("2^-1"), 0.5)
        self.assertEqual(v("8/2/2"), 2)
        self.assertEqual(v("2-3-4"), -5)
        self.assertEqual(v("-x^2", x=3), -9)

    def test_forma_textual_mostra_a_precedencia(self):
        self.assertEqual(para_texto(compilar("-2^2")), "(-(2 ^ 2))")
        self.assertEqual(para_texto(compilar("2^3^2")), "(2 ^ (3 ^ 2))")
        self.assertEqual(para_texto(compilar("1+2*3")), "(1 + (2 * 3))")

    def test_etapas_terminam_no_resultado(self):
        passos = etapas(compilar("(1+2)*3"))
        self.assertEqual(passos[-1]["valor"], 9)
        self.assertEqual([p["texto"] for p in passos], ["(1 + 2)", "((1 + 2) * 3)"])

    def test_notacao_cientifica_e_decimais(self):
        self.assertEqual(v("1e3"), 1000)
        self.assertEqual(v("1E-3"), 0.001)
        self.assertEqual(v(".5"), 0.5)
        self.assertEqual(v("5."), 5)
        self.assertEqual(v("2e+2"), 200)

    def test_espacos_e_sinais_unicode_da_calculadora(self):
        self.assertEqual(v(" 6 \u00f7 3 \u00d7 2 \u2212 1 "), 3)

    def test_expoente_sem_digitos_nao_e_consumido(self):
        self.assertEqual(codigo(v, "1e"), "token-inesperado")
        self.assertEqual(codigo(v, "2e+"), "token-inesperado")

    def test_posicao_do_erro(self):
        with self.assertRaises(ErroNumerilab) as ctx:
            tokenizar("1 + $")
        self.assertEqual(ctx.exception.detalhes["posicao"], 4)

    def test_limites_sao_exatos(self):
        self.assertEqual(v("(" * 63 + "1" + ")" * 63), 1)
        self.assertEqual(codigo(v, "(" * 65 + "1" + ")" * 65), "aninhamento-excessivo")
        self.assertEqual(v("0" * 500), 0)
        self.assertEqual(codigo(v, "1" * 501), "expressao-longa")

    def test_so_variaveis_declaradas(self):
        self.assertEqual(codigo(avaliar_expressao, "y+1", {"x": 1}), "variavel-desconhecida")
        self.assertEqual(v("x*y", x=2, y=5), 10)

    def test_tentativas_de_execucao_dinamica_sao_apenas_sintaxe_invalida(self):
        for texto in ["__import__('os')", "exec('1')", "eval(1)", "a.b", "x;y", "1; 2", "[1]", "{}", "x=1", "'a'", "`1`"]:
            with self.subTest(texto=texto):
                with self.assertRaises(ErroNumerilab):
                    avaliar_expressao(texto, {"x": 1})

    def test_overflow_e_underflow(self):
        self.assertEqual(codigo(v, "10^400"), "overflow")
        self.assertEqual(codigo(v, "1e300*1e300"), "overflow")
        r = avaliar_expressao("1e-200*1e-200")
        self.assertEqual((r["valor"], r["avisos"]), (0.0, ["underflow-zero"]))

    def test_nao_ha_resultado_complexo(self):
        self.assertEqual(codigo(v, "(-1)^0.5"), "dominio-invalido")
        self.assertEqual(v("(-8)^3"), -512)
        self.assertEqual(v("0^0"), 1)

    def test_funcao_usada_como_variavel_e_vice_versa(self):
        self.assertEqual(codigo(v, "sin"), "variavel-desconhecida")
        self.assertEqual(codigo(v, "pi(2)"), "funcao-desconhecida")


class RaizesTests(unittest.TestCase):
    def test_bissecao_garantia_de_erro(self):
        f = criar_funcao("x^3-x-2")
        r = bissecao(f, 1, 2, tol=1e-9)
        ref = 1.5213797068045676
        self.assertLessEqual(abs(r["raiz"] - ref), r["erro_estimado"])
        self.assertLessEqual(r["n_iteracoes"], math.ceil(math.log2(1 / 1e-9)) + 1)

    def test_bissecao_polo_com_mudanca_de_sinal_gera_aviso(self):
        # 1/x troca de sinal em 0 sem ter raiz: o teste de sinal não basta sem continuidade.
        r = bissecao(criar_funcao("1/(x-0.3)"), 0, 1)
        self.assertIn("possivel-descontinuidade", r["avisos"])
        r = bissecao(criar_funcao("tan(x)"), 1, 2)
        self.assertIn("possivel-descontinuidade", r["avisos"])

    def test_bissecao_com_funcao_continua_nao_avisa(self):
        self.assertNotIn("possivel-descontinuidade", bissecao(criar_funcao("x^2-2"), 0, 2)["avisos"])

    def test_bissecao_limite_de_iteracoes(self):
        r = bissecao(criar_funcao("x^2-2"), 0, 2, tol=1e-300, max_iter=10)
        self.assertFalse(r["convergiu"])
        self.assertEqual(r["motivo"], "max-iter")
        self.assertIn("limite-de-iteracoes", r["avisos"])

    def test_tolerancia_abaixo_da_precisao_e_sinalizada(self):
        r = bissecao(criar_funcao("x^2-2"), 0, 2, tol=1e-17, max_iter=200)
        self.assertIn("tolerancia-abaixo-da-precisao", r["avisos"])

    def test_newton_derivada_nula_e_escala(self):
        self.assertEqual(codigo(newton, criar_funcao("x^2-2"), 0, criar_funcao("2*x")), "derivada-nula")
        r = newton(lambda x: (x*x - 2)*1e-100, 1, lambda x: 2*x*1e-100)
        self.assertAlmostEqual(r["raiz"], math.sqrt(2), places=12)

    def test_newton_divergencia(self):
        # f = cbrt-like: x^(1/3) oscila/diverge em Newton, mas usamos arctan para divergir limpo
        r = None
        try:
            r = newton(criar_funcao("atan(x)"), 2.0, criar_funcao("1/(1+x^2)"), max_iter=50)
        except ErroNumerilab as e:
            # o passo explode e a derivada de atan some antes do limite de |x|: os dois diagnósticos são válidos
            self.assertIn(e.codigo, ("divergencia", "derivada-nula"))
        else:
            self.fail("atan com x0=2 deveria divergir: %r" % r["motivo"])

    def test_newton_ciclo(self):
        # f = x^3 - 2x + 2 com x0 = 0 alterna entre 0 e 1
        r = newton(criar_funcao("x^3-2*x+2"), 0.0, criar_funcao("3*x^2-2"), max_iter=50)
        self.assertEqual(r["motivo"], "ciclo")
        self.assertFalse(r["convergiu"])
        self.assertIn("ciclo-detectado", r["avisos"])

    def test_newton_raiz_multipla_converge_linearmente_e_avisa(self):
        r = newton(criar_funcao("(x-1)^2"), 3.0, criar_funcao("2*(x-1)"), tol=1e-10)
        self.assertTrue(r["convergiu"])
        self.assertAlmostEqual(r["ordem_observada"], 1.0, delta=0.15)
        self.assertIn("convergencia-linear-raiz-multipla-provavel", r["avisos"])

    def test_newton_derivada_numerica_avisa_e_converge(self):
        r = newton(criar_funcao("x^2-2"), 1.0)
        self.assertIn("derivada-numerica", r["avisos"])
        self.assertAlmostEqual(r["raiz"], math.sqrt(2), places=9)

    def test_secante_horizontal_e_parametros(self):
        self.assertEqual(codigo(secante, criar_funcao("5"), 0, 1), "secante-horizontal")
        self.assertEqual(codigo(secante, criar_funcao("x"), 1, 1), "parametro-invalido")

    def test_criterios_de_parada_invalidos(self):
        f = criar_funcao("x-1")
        for tol in (0, -1e-3, float("nan"), float("inf")):
            with self.subTest(tol=tol):
                self.assertEqual(codigo(bissecao, f, 0, 3, tol), "parametro-invalido")
        for n in (0, -1, 1.5, True):
            with self.subTest(n=n):
                self.assertEqual(codigo(bissecao, f, 0, 3, 1e-8, n), "parametro-invalido")
        self.assertEqual(codigo(bissecao, f, 0, 3, 1e-8, 10 ** 6), "limite-excedido")

    def test_resultado_nao_finito_na_funcao(self):
        self.assertEqual(codigo(bissecao, criar_funcao("1/x"), -1, 1), "divisao-por-zero")

    def test_ordens_de_convergencia_observadas(self):
        f, df = criar_funcao("x^2-2"), criar_funcao("2*x")
        self.assertAlmostEqual(bissecao(f, 0, 2, 1e-13)["ordem_observada"], 1.0, delta=0.05)
        self.assertAlmostEqual(newton(f, 1.0, df, 1e-14)["ordem_observada"], 2.0, delta=0.4)
        p = secante(criar_funcao("x^3-x-2"), 1, 2, 1e-14)["ordem_observada"]
        self.assertTrue(p is not None and 1.3 < p < 1.9, p)

    def test_ordem_observada_exige_dados(self):
        self.assertIsNone(ordem_observada([1e-1, 1e-2]))
        self.assertIsNone(ordem_observada([1e-20, 1e-21, 1e-22]))  # abaixo do piso


class IntegracaoTests(unittest.TestCase):
    def test_polinomios_exatos(self):
        # trapézios é exato para grau 1; Simpson para grau 3.
        self.assertAlmostEqual(trapezios(criar_funcao("3*x+1"), 0, 2, 4)["valor"], 8, places=14)
        self.assertAlmostEqual(simpson(criar_funcao("x^3-2*x^2+x"), 0, 2, 2)["valor"], 2 / 3, places=14)

    def test_seno_de_0_a_pi(self):
        self.assertAlmostEqual(simpson(criar_funcao("sin(x)"), 0, math.pi, 100)["valor"], 2, places=7)

    def test_ordens_teoricas_em_funcao_suave(self):
        f = criar_funcao("exp(x)")
        exato = math.e - 1

        def ordem(fn, ns):
            e = [abs(fn(f, 0, 1, n)["valor"] - exato) for n in ns]
            return math.log(e[0] / e[1]) / math.log(ns[1] / ns[0])
        self.assertAlmostEqual(ordem(trapezios, (8, 16)), 2, delta=0.05)
        self.assertAlmostEqual(ordem(simpson, (8, 16)), 4, delta=0.1)

    def test_hipotese_de_suavidade_violada_reduz_a_ordem(self):
        # sqrt(x) não tem derivada limitada em 0: Simpson fica em ordem 1,5, não 4.
        f = criar_funcao("sqrt(x)")
        e = [abs(simpson(f, 0, 1, n)["valor"] - 2 / 3) for n in (64, 128)]
        p = math.log(e[0] / e[1]) / math.log(2)
        self.assertAlmostEqual(p, 1.5, delta=0.1)

    def test_estimativa_de_erro_e_consistente_com_o_erro_real(self):
        r = simpson(criar_funcao("exp(x)"), 0, 1, 8)
        real = abs(r["valor"] - (math.e - 1))
        self.assertLess(abs(r["erro_estimado"] - real) / real, 0.1)

    def test_singularidade_e_recusada(self):
        self.assertEqual(codigo(trapezios, criar_funcao("1/x"), 0, 1, 10), "divisao-por-zero")
        self.assertEqual(codigo(simpson, criar_funcao("ln(x)"), 0, 1, 10), "dominio-invalido")

    def test_parametros(self):
        f = criar_funcao("x")
        self.assertEqual(codigo(simpson, f, 0, 1, 3), "parametro-invalido")
        self.assertEqual(codigo(simpson, f, 1, 0, 4), "intervalo-invalido")
        self.assertEqual(codigo(trapezios, f, 0, 1, 0), "parametro-invalido")
        self.assertEqual(codigo(trapezios, f, 0, 1, 2 * 10 ** 6), "limite-excedido")

    def test_soma_compensada_vence_a_soma_ingenua(self):
        # integral de 0 a 1 da constante 1e-3·... em muitos subintervalos: erro de arredondamento controlado
        r = trapezios(criar_funcao("0.1"), 0, 1, 100000)
        self.assertAlmostEqual(r["valor"], 0.1, delta=1e-15)


class InterpolacaoTests(unittest.TestCase):
    def test_polinomio_de_grau_2_e_reproduzido_exatamente(self):
        xs, ys = [0, 1, 2], [1, 3, 7]  # 1 + x + x²
        for fn in (lagrange, newton_diferencas_divididas):
            self.assertAlmostEqual(fn(xs, ys, 1.5)["valor"], 4.75, places=14)
            self.assertAlmostEqual(fn(xs, ys, 0)["valor"], 1, places=14)

    def test_pontos_repetidos_e_quase_repetidos(self):
        self.assertEqual(codigo(lagrange, [0, 1, 1], [0, 1, 2], 0.5), "pontos-repetidos")
        self.assertEqual(codigo(newton_diferencas_divididas, [0, 1, 1], [0, 1, 2], 0.5), "pontos-repetidos")
        r = lagrange([0, 1, 1 + 1e-14], [0, 1, 2], 0.5)
        self.assertIn("nos-quase-repetidos", r["avisos"])

    def test_extrapolacao_e_grau_alto_avisam(self):
        self.assertIn("extrapolacao", lagrange([0, 1], [0, 1], 2)["avisos"])
        xs = nos_igualmente_espacados(0, 1, 25)
        self.assertIn("grau-alto", lagrange(xs, [x for x in xs], 0.5)["avisos"])

    def test_custos_diferentes(self):
        xs = nos_igualmente_espacados(0, 1, 10)
        ys = [x * x for x in xs]
        self.assertGreater(lagrange(xs, ys, 0.3)["operacoes"], newton_diferencas_divididas(xs, ys, 0.3)["operacoes"] // 2)

    def test_dimensoes(self):
        self.assertEqual(codigo(lagrange, [0, 1], [0], 0.5), "dimensao-invalida")
        self.assertEqual(codigo(lagrange, [0], [0], 0.5), "dimensao-invalida")

    def test_nos_de_chebyshev_ficam_dentro_e_ordenados(self):
        xs = nos_chebyshev(-1, 1, 11)
        self.assertEqual(xs, sorted(xs))
        self.assertTrue(all(-1 < x < 1 for x in xs))

    def test_runge_nos_igualmente_espacados_pioram_e_chebyshev_nao(self):
        # Hipótese verificada, não assumida: f = 1/(1+25x²) em [-1, 1].
        f = lambda x: 1 / (1 + 25 * x * x)  # noqa: E731
        pts = [-1 + 2 * i / 400 for i in range(401)]

        def erro_max(nos_fn, n):
            xs = nos_fn(-1, 1, n)
            ys = [f(x) for x in xs]
            return max(abs(newton_diferencas_divididas(xs, ys, x)["valor"] - f(x)) for x in pts)
        self.assertGreater(erro_max(nos_igualmente_espacados, 21), erro_max(nos_igualmente_espacados, 11))
        self.assertLess(erro_max(nos_chebyshev, 21), erro_max(nos_chebyshev, 11))


class AlgebraLinearTests(unittest.TestCase):
    def test_sistema_2x2(self):
        r = resolver_gauss([[2, 1], [1, 3]], [3, 5])
        self.assertEqual(r["classificacao"], "determinado")
        self.assertAlmostEqual(r["solucao"][0], 0.8, places=14)
        self.assertAlmostEqual(r["determinante"], 5, places=13)
        self.assertLess(r["residuo_inf"], 1e-14)

    def test_pivoteamento_evita_divisao_por_zero(self):
        r = resolver_gauss([[0, 1], [1, 0]], [2, 3])
        self.assertEqual(r["solucao"], [3.0, 2.0])
        self.assertEqual(r["determinante"], -1.0)

    def test_pivo_minusculo_com_pivoteamento_parcial_e_preciso(self):
        # Exemplo clássico: sem pivoteamento, 1e-20 destrói a solução.
        r = resolver_gauss([[1e-20, 1], [1, 1]], [1, 2])
        self.assertAlmostEqual(r["solucao"][0], 1.0, places=12)
        self.assertAlmostEqual(r["solucao"][1], 1.0, places=12)

    def test_classificacao(self):
        self.assertEqual(resolver_gauss([[1, 1], [2, 2]], [1, 2])["classificacao"], "indeterminado")
        self.assertEqual(resolver_gauss([[1, 1], [2, 2]], [1, 3])["classificacao"], "incompativel")
        r = resolver_gauss([[1, 1], [2, 2]], [1, 2])
        self.assertEqual(r["graus_de_liberdade"], 1)
        self.assertEqual(r["posto"], 1)
        self.assertEqual(r["determinante"], 0.0)
        self.assertIsNone(resolver_gauss([[1, 1], [2, 2]], [1, 3])["solucao"])

    def test_condicionamento_hilbert(self):
        n = 8
        H = [[1 / (i + j + 1) for j in range(n)] for i in range(n)]
        r = resolver_gauss(H, [1.0] * n)
        self.assertGreater(r["condicao_inf"], 1e9)
        self.assertIn("mal-condicionada", r["avisos"])
        self.assertLess(r["residuo_relativo"], 1e-14)  # resíduo pequeno não garante erro pequeno

    def test_quase_singular(self):
        r = resolver_gauss([[1, 2], [1, 2 + 1e-15]], [3, 3])
        self.assertTrue(any(a in r["avisos"] for a in ("mal-condicionada", "singular-numericamente",
                                                       "decisao-de-posto-depende-da-tolerancia")), r["avisos"])

    def test_entradas_invalidas(self):
        self.assertEqual(codigo(resolver_gauss, [[1, 2], [3]], [1, 2]), "dimensao-invalida")
        self.assertEqual(codigo(resolver_gauss, [[1, 2], [3, 4]], [1]), "dimensao-invalida")
        self.assertEqual(codigo(resolver_gauss, [[1, float("nan")], [3, 4]], [1, 2]), "parametro-invalido")
        self.assertEqual(codigo(resolver_gauss, [[1.0] * 51] * 51, [1.0] * 51), "limite-excedido")

    def test_gauss_seidel_dominante_converge(self):
        r = gauss_seidel([[4, 1], [1, 3]], [1, 2], tol=1e-12)
        self.assertTrue(r["convergiu"])
        self.assertTrue(r["diagonal_dominante"])
        self.assertAlmostEqual(r["solucao"][0], 1 / 11, places=10)

    def test_gauss_seidel_sem_dominancia_avisa_ou_diverge(self):
        try:
            r = gauss_seidel([[1, 2], [3, 1]], [3, 4])
            self.assertIn("sem-dominancia-diagonal-convergencia-nao-garantida", r["avisos"])
            self.assertFalse(r["convergiu"])
        except ErroNumerilab as e:
            self.assertEqual(e.codigo, "divergencia")

    def test_gauss_seidel_diagonal_nula_e_nao_quadrada(self):
        self.assertEqual(codigo(gauss_seidel, [[0, 1], [1, 0]], [1, 1]), "diagonal-nula")
        self.assertEqual(codigo(gauss_seidel, [[1, 1, 1], [1, 2, 3]], [1, 2]), "sistema-nao-quadrado")


class FormatacaoTests(unittest.TestCase):
    def test_exemplos(self):
        self.assertEqual(formatar_numero(1 / 3), "0,333333333333")
        self.assertEqual(formatar_numero(0.1 + 0.2), "0,3")
        self.assertEqual(formatar_numero(-0.0), "0")
        self.assertEqual(formatar_numero(1e21), "1e+21")
        self.assertEqual(formatar_numero(2.5, virgula=False), "2.5")

    def test_nao_finitos_sao_recusados(self):
        for x in (float("inf"), float("-inf"), float("nan")):
            self.assertEqual(codigo(formatar_numero, x), "nao-finito")

    def test_comparacao_com_tolerancias_e_ulp(self):
        self.assertTrue(comparar(1.0, 1.0 + 1e-13, rtol=1e-12))
        self.assertFalse(comparar(1.0, 1.0 + 1e-10, rtol=1e-12))
        self.assertTrue(comparar(1.0, 1.0000000000000002, rtol=0, ulp=1))
        self.assertTrue(comparar(0.0, 1e-20, atol=1e-18))
        self.assertTrue(comparar(float("inf"), float("inf")))


class PropriedadesTests(unittest.TestCase):
    """Testes de propriedades (hypothesis, sementes derandomizadas para o CI ser reprodutível)."""

    @settings(max_examples=150, deadline=None, derandomize=True)
    @given(st.floats(-1e6, 1e6), st.floats(-1e6, 1e6))
    def test_expressao_soma_e_produto_batem_com_python(self, a, b):
        self.assertEqual(v("x+y", x=a, y=b), a + b)
        self.assertEqual(v("x*y", x=a, y=b), a * b)

    @settings(max_examples=100, deadline=None, derandomize=True)
    @given(st.floats(-1e3, 1e3).filter(lambda x: x != 0), st.integers(2, 8))
    def test_potencia_inteira_e_negativo(self, x, k):
        self.assertEqual(v("-x^k", x=x, k=k), -math.pow(x, k))

    @settings(max_examples=100, deadline=None, derandomize=True)
    @given(st.floats(-1e15, 1e15, allow_nan=False))
    def test_formatar_e_reler_perde_no_maximo_12_digitos(self, x):
        texto = formatar_numero(x, 12, virgula=False)
        y = float(texto)
        self.assertTrue(comparar(y, x, rtol=6e-12, atol=1e-300), (x, texto))

    @settings(max_examples=60, deadline=None, derandomize=True)
    @given(st.floats(0.5, 5), st.floats(-3, 3))
    def test_bissecao_acha_a_raiz_de_funcao_linear(self, c, d):
        # f(x) = c(x - d) em [d - 1, d + 2]
        f = criar_funcao("c*(x-d)") if False else (lambda x: c * (x - d))
        r = bissecao(f, d - 1, d + 2, tol=1e-12)
        self.assertLessEqual(abs(r["raiz"] - d), 1e-11)

    @settings(max_examples=60, deadline=None, derandomize=True)
    @given(st.lists(st.floats(-5, 5), min_size=3, max_size=6, unique=True),
           st.lists(st.floats(-5, 5), min_size=6, max_size=6))
    def test_lagrange_e_newton_concordam_e_passam_pelos_pontos(self, xs, ys):
        xs = sorted(xs)
        if min(b - a for a, b in zip(xs, xs[1:])) < 1e-2:
            return
        ys = ys[: len(xs)]
        for xi, yi in zip(xs, ys):
            self.assertAlmostEqual(lagrange(xs, ys, xi)["valor"], yi, delta=1e-8 * (1 + abs(yi)))
            self.assertAlmostEqual(newton_diferencas_divididas(xs, ys, xi)["valor"], yi, delta=1e-8 * (1 + abs(yi)))
        x = (xs[0] + xs[-1]) / 2
        a, b = lagrange(xs, ys, x)["valor"], newton_diferencas_divididas(xs, ys, x)["valor"]
        self.assertTrue(comparar(a, b, rtol=1e-8, atol=1e-8))

    @settings(max_examples=60, deadline=None, derandomize=True)
    @given(st.integers(2, 6), st.randoms(use_true_random=False))
    def test_gauss_deixa_residuo_pequeno_em_matrizes_dominantes(self, n, rnd):
        A = [[rnd.uniform(-1, 1) for _ in range(n)] for _ in range(n)]
        for i in range(n):
            A[i][i] = sum(abs(x) for x in A[i]) + 1.0  # dominante => bem condicionada
        b = [rnd.uniform(-5, 5) for _ in range(n)]
        r = resolver_gauss(A, b)
        self.assertEqual(r["classificacao"], "determinado")
        self.assertLess(r["residuo_relativo"], 1e-14)
        s = gauss_seidel(A, b, tol=1e-13, max_iter=2000)
        self.assertTrue(s["convergiu"])
        self.assertTrue(comparar(max(abs(a - c) for a, c in zip(r["solucao"], s["solucao"])), 0.0, atol=1e-9))

    @settings(max_examples=40, deadline=None, derandomize=True)
    @given(st.floats(0.1, 3), st.floats(0.1, 3))
    def test_simpson_integra_cubicas_exatamente(self, c3, c0):
        f = lambda x: c3 * x ** 3 + c0  # noqa: E731
        exato = c3 / 4 * 2 ** 4 + c0 * 2
        self.assertTrue(comparar(simpson(f, 0, 2, 2)["valor"], exato, rtol=1e-13))

    @settings(max_examples=60, deadline=None, derandomize=True)
    @given(st.floats(-1e300, 1e300), st.floats(-1e300, 1e300))
    def test_distancia_ulp_e_simetrica_e_zero_so_para_iguais(self, a, b):
        self.assertEqual(distancia_ulp(a, b), distancia_ulp(b, a))
        self.assertEqual(distancia_ulp(a, b) == 0, a == b)


class FalsaPosicaoTests(unittest.TestCase):
    def test_illinois_nao_trava_em_funcao_desbalanceada(self):
        # x^10 - 1 em [0, 2]: a falsa posição clássica trava o extremo 2 por dezenas
        # de iterações; a variante Illinois converge em poucas.
        r = falsa_posicao(lambda x: x ** 10 - 1, 0, 2, tol=1e-12)
        self.assertTrue(r["convergiu"])
        self.assertLessEqual(r["n_iteracoes"], 60)
        self.assertLessEqual(abs(r["raiz"] - 1.0), 1e-9)

    def test_concorda_com_bissecao(self):
        f = criar_funcao("x^3-x-2")
        rb = bissecao(f, 1, 2, tol=1e-12)
        rf = falsa_posicao(f, 1, 2, tol=1e-12)
        self.assertLessEqual(abs(rb["raiz"] - rf["raiz"]), 1e-9)


class DerivacaoTests(unittest.TestCase):
    def test_central_mais_precisa_que_unilateral(self):
        f = math.sin
        c = derivada_numerica(f, 1.0, "central")
        p = derivada_numerica(f, 1.0, "progressiva")
        self.assertLess(abs(c["valor"] - math.cos(1.0)), abs(p["valor"] - math.cos(1.0)))

    def test_estimativa_de_richardson_tem_a_magnitude_do_erro(self):
        f = lambda x: x ** 3 - 2 * x  # noqa: E731
        r = derivada_numerica(f, 2.0, "central")
        erro_real = abs(r["valor"] - 10.0)
        if erro_real > 0 and r["erro_estimado"] > 0:
            self.assertLessEqual(r["erro_estimado"] / erro_real, 100)

    def test_metodo_invalido_e_h_invalido(self):
        with self.assertRaises(ErroNumerilab):
            derivada_numerica(math.sin, 1.0, "diagonal")
        with self.assertRaises(ErroNumerilab):
            derivada_numerica(math.sin, 1.0, "central", h=0)


class MatrizesNovasTests(unittest.TestCase):
    def test_singular_recusada_com_codigo_proprio(self):
        with self.assertRaises(ErroNumerilab) as ctx:
            inversa([[1, 2], [2, 4]])
        self.assertEqual(ctx.exception.codigo, "singular")
        self.assertEqual(ctx.exception.categoria, "aplicabilidade")

    def test_inversa_vezes_original_e_identidade(self):
        A = [[4.0, -2.0, 1.0], [-2.0, 4.0, -2.0], [1.0, -2.0, 4.0]]
        r = inversa(A)
        self.assertLessEqual(r["residuo_inf"], 1e-13)
        self.assertEqual(r["avisos"], [])

    def test_determinante_de_singular_e_zero(self):
        self.assertEqual(determinante([[1, 2], [2, 4]]), 0.0)

    def test_transposta_involucao(self):
        A = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]
        self.assertEqual(transposta(transposta(A)), A)

    def test_gauss_jordan_concorda_com_eliminacao(self):
        A = [[0, 2, 1], [1, 1, 1], [2, 1, 0]]
        b = [4, 6, 3]
        rg = resolver_gauss(A, b)
        rj = gauss_jordan(A, b)
        self.assertEqual(rg["classificacao"], rj["classificacao"])
        self.assertLessEqual(max(abs(x - y) for x, y in zip(rg["solucao"], rj["solucao"])), 1e-13)
        self.assertLessEqual(rj["residuo_relativo"], 1e-14)


if __name__ == "__main__":
    unittest.main()

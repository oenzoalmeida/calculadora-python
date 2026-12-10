"""Executa a tabela compartilhada tests/casos-numerilab.json no núcleo Python.

A mesma tabela roda em tests/numerilab.test.mjs. Os valores de referência foram
calculados com mpmath (ferramentas/gerar_referencias.py), então passar aqui prova
concordância com uma referência independente, não só com a versão JavaScript.
Não importa tkinter.
"""

import json
import math
import unittest
from pathlib import Path

from numerilab import (
    ErroNumerilab, avaliar_expressao, bissecao, criar_funcao, derivada_numerica, determinante,
    distancia_ulp, falsa_posicao, formatar_numero, gauss_jordan, gauss_seidel, inversa,
    lagrange, matriz_vetor, multiplicar_escalar, multiplicar_matrizes, newton,
    newton_diferencas_divididas, norma_vetor, produto_escalar, resolver_gauss, secante,
    simpson, somar_matrizes, subtrair_matrizes, transposta, trapezios,
)
from numerilab.errors import CATEGORIAS

TABELA = json.loads((Path(__file__).parent / "casos-numerilab.json").read_text("utf-8"))


def norma_inf(v):
    return max(abs(x) for x in v)


class TabelaTests(unittest.TestCase):
    def test_categorias_iguais_as_do_javascript(self):
        self.assertEqual(TABELA["categorias_erro"], CATEGORIAS)

    def test_expressoes_contra_mpmath(self):
        for c in TABELA["expressoes"]:
            with self.subTest(expr=c["expr"]):
                r = avaliar_expressao(c["expr"], c["vars"])
                self.assertLessEqual(distancia_ulp(r["valor"], c["esperado"]), c["ulp"],
                                     (r["valor"], c["esperado"]))

    def test_expressoes_invalidas_dao_o_codigo_certo(self):
        for c in TABELA["expressoes_erro"]:
            with self.subTest(expr=c["expr"][:40]):
                with self.assertRaises(ErroNumerilab) as ctx:
                    avaliar_expressao(c["expr"], {"x": 1.0})
                self.assertEqual(ctx.exception.codigo, c["codigo"])

    def test_avisos_de_underflow(self):
        for c in TABELA["expressoes_avisos"]:
            with self.subTest(expr=c["expr"]):
                r = avaliar_expressao(c["expr"])
                self.assertEqual(r["avisos"], c["avisos"])
                self.assertEqual(r["valor"], c["valor"])

    def _raiz(self, c):
        f = criar_funcao(c["expr"])
        p = c["params"]
        if c["metodo"] == "bissecao":
            return bissecao(f, p["a"], p["b"], c["tol"])
        if c["metodo"] == "falsa-posicao":
            return falsa_posicao(f, p["a"], p["b"], c["tol"])
        if c["metodo"] == "newton":
            return newton(f, p["x0"], criar_funcao(p["df"]), c["tol"])
        return secante(f, p["x0"], p["x1"], c["tol"])

    def test_raizes(self):
        for c in TABELA["raizes"]:
            with self.subTest(metodo=c["metodo"], expr=c["expr"]):
                r = self._raiz(c)
                if "motivos" in c:
                    self.assertIn(r["motivo"], c["motivos"])
                    self.assertEqual(r["convergiu"], r["motivo"] != "residuo-zero")
                else:
                    self.assertEqual(r["convergiu"], c.get("convergiu", True))
                if "motivo" in c:
                    self.assertEqual(r["motivo"], c["motivo"])
                if r["motivo"].startswith("residuo-zero"):
                    self.assertIn("residuo-zero-nao-e-convergencia", r["avisos"])
                self.assertLessEqual(abs(r["raiz"] - c["ref"]), 10 * c["tol"] * max(1.0, abs(c["ref"])))

    def test_raizes_erros(self):
        for c in TABELA["raizes_erro"]:
            with self.subTest(metodo=c["metodo"], expr=c["expr"]):
                f = criar_funcao(c["expr"])
                p = c["params"]
                with self.assertRaises(ErroNumerilab) as ctx:
                    if c["metodo"] == "bissecao":
                        bissecao(f, p["a"], p["b"])
                    elif c["metodo"] == "falsa-posicao":
                        falsa_posicao(f, p["a"], p["b"])
                    elif c["metodo"] == "newton":
                        newton(f, p["x0"], criar_funcao(p["df"]))
                    else:
                        secante(f, p["x0"], p["x1"])
                self.assertEqual(ctx.exception.codigo, c["codigo"])

    def test_integracao_contra_regra_em_precisao_alta(self):
        for c in TABELA["integracao"]:
            with self.subTest(metodo=c["metodo"], expr=c["expr"]):
                f = criar_funcao(c["expr"])
                fn = trapezios if c["metodo"] == "trapezios" else simpson
                v = fn(f, c["a"], c["b"], c["n"])["valor"]
                self.assertLessEqual(abs(v - c["regra_mp"]), 1e-13 * max(1.0, abs(c["regra_mp"])))

    def test_interpolacao_contra_mpmath(self):
        for c in TABELA["interpolacao"]:
            for fn in (lagrange, newton_diferencas_divididas):
                with self.subTest(fn=fn.__name__, xs=c["xs"][:3]):
                    v = fn(c["xs"], c["ys"], c["x"])["valor"]
                    self.assertLessEqual(abs(v - c["ref"]), 1e-12 * max(1.0, abs(c["ref"])))

    def test_sistemas(self):
        for c in TABELA["sistemas"]:
            with self.subTest(A=str(c["A"])[:40], b=c["b"]):
                r = resolver_gauss(c["A"], c["b"])
                self.assertEqual(r["classificacao"], c["classificacao"])
                if c["classificacao"] == "determinado":
                    rtol = 1e-3 if c.get("mal_condicionado") else 1e-13
                    erro = norma_inf([a - b for a, b in zip(r["solucao"], c["solucao"])])
                    self.assertLessEqual(erro, rtol * norma_inf(c["solucao"]))
                    if c.get("mal_condicionado"):
                        self.assertIn("mal-condicionada", r["avisos"])

    def test_gauss_seidel(self):
        for c in TABELA["gauss_seidel"]:
            with self.subTest(A=str(c["A"])):
                if c["convergiu"]:
                    r = gauss_seidel(c["A"], c["b"])
                    self.assertTrue(r["convergiu"])
                    erro = norma_inf([a - b for a, b in zip(r["solucao"], c["solucao"])])
                    self.assertLessEqual(erro, 1e-8)
                else:
                    try:
                        r = gauss_seidel(c["A"], c["b"])
                        self.assertFalse(r["convergiu"])
                    except ErroNumerilab as e:
                        self.assertEqual(e.codigo, "divergencia")

    def test_gauss_jordan_nas_mesmas_tabelas_da_eliminacao(self):
        for c in TABELA["sistemas"]:
            with self.subTest(A=str(c["A"])[:40], b=c["b"]):
                r = gauss_jordan(c["A"], c["b"])
                self.assertEqual(r["classificacao"], c["classificacao"])
                if c["classificacao"] == "determinado":
                    rtol = 1e-3 if c.get("mal_condicionado") else 1e-13
                    erro = norma_inf([a - b for a, b in zip(r["solucao"], c["solucao"])])
                    self.assertLessEqual(erro, rtol * norma_inf(c["solucao"]))
                    self.assertLessEqual(r["residuo_relativo"], 1e-12)

    def test_derivacao_contra_mpmath(self):
        for c in TABELA["derivacao"]:
            with self.subTest(expr=c["expr"], metodo=c["metodo"]):
                f = criar_funcao(c["expr"])
                r = derivada_numerica(f, c["x"], c["metodo"])
                self.assertLessEqual(abs(r["valor"] - c["ref"]), c["folga"] * max(1.0, abs(c["ref"])))
                if c["metodo"] == "central":
                    self.assertIsNotNone(r["erro_estimado"])

    def test_matrizes(self):
        for c in TABELA["matrizes"]:
            with self.subTest(op=c["op"]):
                op = c["op"]
                if op == "somar":
                    r = somar_matrizes(c["A"], c["B"])
                elif op == "subtrair":
                    r = subtrair_matrizes(c["A"], c["B"])
                elif op == "multiplicar":
                    r = multiplicar_matrizes(c["A"], c["B"])
                elif op == "escalar":
                    r = multiplicar_escalar(c["A"], c["c"])
                elif op == "transposta":
                    r = transposta(c["A"])
                elif op == "matriz-vetor":
                    r = matriz_vetor(c["A"], c["v"])
                elif op == "produto-escalar":
                    self.assertLessEqual(abs(produto_escalar(c["u"], c["v"]) - c["ref"]), 1e-13)
                    continue
                elif op == "norma":
                    self.assertLessEqual(abs(norma_vetor(c["v"]) - c["ref"]), 1e-13)
                    continue
                elif op == "determinante":
                    self.assertLessEqual(abs(determinante(c["A"]) - c["ref"]), 1e-12 * max(1.0, abs(c["ref"])))
                    continue
                else:
                    r = inversa(c["A"])["inversa"]
                ref = c["ref"]
                if isinstance(ref[0], list):
                    erro = max(abs(r[i][j] - ref[i][j]) for i in range(len(ref)) for j in range(len(ref[0])))
                else:
                    erro = norma_inf([a - b for a, b in zip(r, ref)])
                self.assertLessEqual(erro, 1e-12)

    def test_formatacao(self):
        for c in TABELA["formatacao"]:
            with self.subTest(x=c["x"], d=c["digitos"]):
                self.assertEqual(formatar_numero(c["x"], c["digitos"]), c["esperado"])

    def test_fuzz_expressoes_aleatorias_contra_mpmath(self):
        # 300 árvores sorteadas com semente fixa; a referência é calculada em mpmath
        # direto da árvore, sem passar pelo parser. Tolerância proporcional à maior
        # magnitude intermediária (cancelamento amplifica o erro relativo).
        for c in TABELA["fuzz_expressoes"]:
            with self.subTest(expr=c["expr"]):
                v = avaliar_expressao(c["expr"], {"x": c["x"]})["valor"]
                self.assertLessEqual(abs(v - c["ref"]), 1e-12 * c["escala"])

    def test_distancia_ulp(self):
        for c in TABELA["ulp"]:
            with self.subTest(a=c["a"], b=c["b"]):
                self.assertEqual(distancia_ulp(c["a"], c["b"]), c["ulp"])


if __name__ == "__main__":
    unittest.main()

import math
import unittest

from numerilab import (
    ErroNumerilab, bissecao, criar_funcao, derivada_numerica, falsa_posicao, lagrange, newton,
    newton_diferencas_divididas, resolver_gauss, secante, simpson, trapezios,
)


class LimitesNumericos(unittest.TestCase):
    def test_residuo_zero_flutuante_nao_e_raiz_exata(self):
        # Regressão da revisão do Complemento 02: (x - 0.1) * 1e-320 perde toda a
        # magnitude por subfluxo a mais de 2e-4 da raiz, então f(c) == 0.0 em double
        # num ponto que NÃO é a raiz matemática (0.1 decimal nem é representável).
        # O método para (não há como melhorar o resíduo), mas o motivo não pode
        # declarar exatidão, o erro estimado não pode ser zerado e o encerramento
        # NÃO é convergência demonstrada (AUD-NL-01): convergiu vem False e o aviso
        # residuo-zero-nao-e-convergencia explica a diferença.
        f = criar_funcao("(x-0.1)*1e-320")
        r = bissecao(f, 0, 1, 1e-13, 200)
        self.assertEqual(r["motivo"], "residuo-zero")
        self.assertFalse(r["convergiu"])
        self.assertIn("residuo-zero-nao-e-convergencia", r["avisos"])
        self.assertEqual(r["residuo"], 0.0)
        self.assertGreater(r["erro_estimado"], 0)  # meia-largura honesta, não 0
        self.assertGreater(abs(r["raiz"] - 0.1), 1e-6)  # o ponto devolvido não é a raiz
        r2 = falsa_posicao(f, 0, 1, 1e-13, 300)
        self.assertEqual(r2["motivo"], "residuo-zero")
        self.assertFalse(r2["convergiu"])
        self.assertIn("residuo-zero-nao-e-convergencia", r2["avisos"])
        self.assertEqual(r2["residuo"], 0.0)
        self.assertGreater(r2["erro_estimado"], 0)
        # Zero num extremo também é zero de ponto flutuante: sem iteração, sem estimativa.
        r3 = bissecao(criar_funcao("x*1e-320"), 0, 1)
        self.assertEqual(r3["motivo"], "residuo-zero-no-extremo")
        self.assertFalse(r3["convergiu"])
        self.assertIn("residuo-zero-nao-e-convergencia", r3["avisos"])
        self.assertIsNone(r3["erro_estimado"])

    def test_aud_nl_01_reproducao_exata_do_caso_da_auditoria(self):
        # AUD-NL-01: bisseção de (x - 0.1) * 1e-320 em [-1, 1] com tol 1e-10.
        # Na v3 o resultado vinha convergiu True com motivo residuo-zero e sem
        # avisos, classificação indevida de convergência. Agora: encerramento por
        # resíduo nulo em float, convergiu False, aviso explícito, erro preservado.
        f = criar_funcao("(x-0.1)*1e-320")
        r = bissecao(f, -1, 1, 1e-10)
        self.assertEqual(r["raiz"], 0.10009765625)
        self.assertEqual(r["residuo"], 0.0)
        self.assertEqual(r["erro_estimado"], 0.00048828125)
        self.assertFalse(r["convergiu"])
        self.assertEqual(r["motivo"], "residuo-zero")
        self.assertIn("residuo-zero-nao-e-convergencia", r["avisos"])

    def test_estagnacao_pela_precisao_nao_e_convergencia(self):
        # Extremos vizinhos em double com tolerância abaixo da precisão: o
        # intervalo não diminui mais e o critério não foi atingido.
        s2 = math.sqrt(2)
        a = math.nextafter(s2, 0.0)
        b = math.nextafter(s2, 3.0)
        for metodo in (bissecao, falsa_posicao):
            r = metodo(lambda x: x * x - 2, a, b, 1e-20)
            self.assertFalse(r["convergiu"])
            self.assertEqual(r["motivo"], "estagnacao")
            self.assertIn("estagnacao-precisao", r["avisos"])
        # Secante: o ponto para de se mover sem resíduo pequeno o bastante.
        r = secante(lambda x: x * x - 2, 1.0, 2.0, 1e-16)
        self.assertFalse(r["convergiu"])
        self.assertEqual(r["motivo"], "estagnacao")
        self.assertIn("estagnacao-precisao", r["avisos"])
        # Newton: correção menor que meio ulp (derivada fornecida íngreme demais).
        x0 = math.nextafter(1.0, 2.0)
        r = newton(lambda x: x - 1, x0, lambda x: 1e8, 1e-20)
        self.assertFalse(r["convergiu"])
        self.assertEqual(r["motivo"], "estagnacao")
        self.assertIn("estagnacao-precisao", r["avisos"])
        # Redimensionar f não faz o resíduo inicial satisfazer sua própria tolerância.
        r = newton(lambda x: (x - 1) * 1e-100, x0, lambda x: 1e-92)
        self.assertFalse(r["convergiu"])
        self.assertEqual(r["motivo"], "estagnacao")

    def test_aud_nl_02_passo_nao_representavel_e_rejeitado(self):
        # AUD-NL-02: derivada_numerica(lambda x: x, 1, h=1e-20) devolvia 0 com
        # erro 0 e sem aviso; o valor correto é 1. Agora o passo que não separa
        # os pontos de avaliação é rejeitado com diagnóstico explícito.
        for metodo in ("central", "progressiva", "regressiva"):
            with self.assertRaises(ErroNumerilab) as ctx:
                derivada_numerica(lambda x: x, 1.0, metodo, 1e-20)
            self.assertEqual(ctx.exception.codigo, "passo-nao-representavel")
        # Com passo representável o resultado correto aparece.
        r = derivada_numerica(lambda x: x, 1.0, "central", 1e-8)
        self.assertAlmostEqual(r["valor"], 1.0, places=6)
        self.assertIsNotNone(r["erro_estimado"])

    def test_refinamento_colapsado_e_distancia_extrema(self):
        r = derivada_numerica(lambda x: x, 1, h=math.ulp(1.0))
        self.assertEqual(r["valor"], 1)
        self.assertIsNone(r["erro_estimado"])
        self.assertIn("refinamento-indisponivel", r["avisos"])
        with self.assertRaises(ErroNumerilab) as ctx:
            derivada_numerica(lambda x: 1, 0, h=1e308)
        self.assertEqual(ctx.exception.codigo, "nao-finito")

    def test_aud_nl_02_cancelamento_e_richardson_refinado(self):
        # Cancelamento: f varia abaixo da precisão dos próprios valores; o
        # diagnóstico é explícito em vez de um 0 silencioso.
        r = derivada_numerica(lambda x: 1e16 + x, 1.0, "central", 1e-8)
        self.assertIn("cancelamento-numerico", r["avisos"])
        # Richardson: o erro estimado é o da aproximação REFINADA devolvida,
        # |D(h/2) - D(h)| / 3, não o da original (que seria 4|Δ|/3).
        r = derivada_numerica(math.sin, 1.0, "central", 1e-4)
        h = 1e-4
        d_h = (math.sin(1 + h) - math.sin(1 - h)) / ((1 + h) - (1 - h))
        d_h2 = (math.sin(1 + h / 2) - math.sin(1 - h / 2)) / ((1 + h / 2) - (1 - h / 2))
        self.assertEqual(r["valor"], d_h2)  # devolve a refinada
        self.assertEqual(r["erro_estimado"], abs(d_h2 - d_h) / 3)  # erro da refinada

    def test_posto_resiste_escala_e_sistema_zero(self):
        for escala in (1e-100, 1.0, 1e100):
            self.assertEqual(resolver_gauss([[escala], [escala]], [escala, 2*escala])["classificacao"], "incompativel")
        self.assertEqual(resolver_gauss([[0.0]], [0.0])["classificacao"], "indeterminado")
        self.assertEqual(resolver_gauss([[0.0]], [1.0])["classificacao"], "incompativel")

    def test_rejeita_resultado_nao_finito(self):
        for metodo in (trapezios, simpson):
            with self.assertRaises(ErroNumerilab) as erro:
                metodo(lambda x: 1e308, 0, 2, 2)
            self.assertEqual(erro.exception.codigo, "nao-finito")
        for metodo in (lagrange, newton_diferencas_divididas):
            with self.assertRaises(ErroNumerilab) as erro:
                metodo([0, 1], [-1e308, 1e308], 2)
            self.assertEqual(erro.exception.codigo, "nao-finito")

import importlib.util
import math
import os
import unittest

from numerilab import ErroNumerilab
from numerilab.desktop import METODOS, executar_metodo, resumo


class FormularioTests(unittest.TestCase):
    def test_exemplos_de_todos_os_metodos(self):
        esperados = {
            "Avaliar expressão": ("valor", 9), "Bisseção": ("raiz", math.sqrt(2)),
            "Falsa posição": ("raiz", math.sqrt(2)), "Newton-Raphson": ("raiz", math.sqrt(2)),
            "Secante": ("raiz", math.sqrt(2)), "Derivação": ("valor", 4),
            "Trapézios": ("valor", 1 / 3), "Simpson": ("valor", 1 / 3),
            "Lagrange": ("valor", 2.25), "Newton (interpolação)": ("valor", 2.25),
            "Eliminação de Gauss": ("solucao", 1 / 11), "Gauss-Jordan": ("solucao", 1 / 11),
            "Gauss-Seidel": ("solucao", 1 / 11),
        }
        self.assertEqual(set(esperados), set(METODOS))
        for nome, (chave, esperado) in esperados.items():
            with self.subTest(nome=nome):
                resposta = executar_metodo(nome, [campo.inicial for campo in METODOS[nome].campos])
                obtido = resposta[chave]
                self.assertAlmostEqual(obtido[0] if isinstance(obtido, list) else obtido, esperado, places=4)
                if "convergiu" in resposta:
                    self.assertTrue(resposta["convergiu"])

    def test_limites_e_entrada_invalida(self):
        with self.assertRaisesRegex(ValueError, "Subintervalos"):
            executar_metodo("Simpson", ["x^2", "0", "1", "2001"])
        with self.assertRaisesRegex(ValueError, "número finito"):
            executar_metodo("Bisseção", ["x", "nan", "1"])
        with self.assertRaisesRegex(ValueError, "lista"):
            executar_metodo("Gauss-Jordan", ["[[true]]", "[1]"])
        with self.assertRaisesRegex(ErroNumerilab, "par"):
            executar_metodo("Simpson", ["x^2", "0", "1", "3"])

    def test_diagnostico_nao_mostra_codigos_internos(self):
        mensagem = resumo({"raiz": 2.0, "residuo": 0.1, "convergiu": False, "motivo": "max-iter",
                           "n_iteracoes": 3, "avisos": ["possivel-descontinuidade", "desconhecido"]})
        self.assertIn("Não convergiu", mensagem)
        self.assertIn("Resíduo: 0,1", mensagem)
        self.assertNotIn("max-iter", mensagem)
        self.assertNotIn("possivel-descontinuidade", mensagem)
        self.assertNotIn("desconhecido", mensagem)

    def test_virgula_decimal_em_parametro_avulso(self):
        r = executar_metodo("Derivação", ["x^2", "2,5"])
        self.assertAlmostEqual(r["valor"], 5, places=6)


class TkTests(unittest.TestCase):
    def test_abre_pela_calculadora_e_correcao_limpa_resultado_antigo(self):
        if importlib.util.find_spec("tkinter") is None:
            if os.getenv("NUMERILAB_EXIGIR_TK") == "1":
                self.fail("Tkinter é obrigatório neste job.")
            self.skipTest("Tkinter não instalado")
        import tkinter as tk
        from tkinter import ttk
        from main import CalculadoraApp
        try:
            janela = tk.Tk()
        except tk.TclError:
            if os.getenv("NUMERILAB_EXIGIR_TK") == "1":
                raise
            self.skipTest("Sem display para abrir Tk.")
        self.addCleanup(janela.destroy)
        app = CalculadoraApp(janela)
        app.adicionar_numero("7")
        self.assertEqual(app.texto_resultado.get(), "7")
        app.botao_numerilab.invoke()
        janela.update()
        painel = app.painel_numerilab.winfo_children()[0]
        seletor = next(w for w in painel.winfo_children() if isinstance(w, ttk.Combobox))
        seletor.set("Simpson")
        seletor.event_generate("<<ComboboxSelected>>")
        janela.update()
        resultado = painel.nametowidget("resultado")
        painel.nametowidget("calcular").invoke()
        self.assertIn("0,333333", resultado.get("1.0", "end"))
        formulario = next(w for w in painel.winfo_children() if isinstance(w, ttk.Frame))
        entrada = next(w for w in formulario.winfo_children() if isinstance(w, ttk.Entry))
        entrada.delete(0, "end")
        self.assertIn("Entradas alteradas", resultado.get("1.0", "end"))
        painel.nametowidget("calcular").invoke()
        self.assertIn("Não foi possível calcular", resultado.get("1.0", "end"))
        app.botao_numerilab.invoke()
        self.assertEqual(len([w for w in janela.winfo_children() if isinstance(w, tk.Toplevel)]), 1)
        self.assertEqual(app.texto_resultado.get(), "7")
        app.painel_numerilab.destroy()
        app.botao_numerilab.invoke()
        self.assertTrue(app.painel_numerilab.winfo_exists())

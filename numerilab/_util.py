"""Auxiliares compartilhados pelos métodos numéricos."""

import math

from .errors import ErroNumerilab

LIMITE_ITERACOES = 10000
LIMITE_SUBINTERVALOS = 1000000
LIMITE_PONTOS = 200
LIMITE_DIMENSAO = 50
H_DIFERENCA_CENTRAL = 6.0554544523933395e-06  # cbrt(eps) de binary64


def exigir_finito(valor, nome):
    if not isinstance(valor, (int, float)) or isinstance(valor, bool) or not math.isfinite(valor):
        raise ErroNumerilab("parametro-invalido", "O parâmetro '%s' precisa ser um número finito." % nome)
    return float(valor)


def exigir_tolerancia(tol):
    tol = exigir_finito(tol, "tolerância")
    if tol <= 0:
        raise ErroNumerilab("parametro-invalido", "A tolerância precisa ser positiva.")
    return tol


def exigir_max_iter(n):
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ErroNumerilab("parametro-invalido", "O limite de iterações precisa ser um inteiro positivo.")
    if n > LIMITE_ITERACOES:
        raise ErroNumerilab("limite-excedido", "O limite de iterações não pode passar de %d." % LIMITE_ITERACOES)
    return n


def avaliar_funcao(f, x):
    """Chama f(x) e recusa resultados não finitos (polos, overflow, NaN)."""
    try:
        y = f(x)
    except ErroNumerilab:
        raise
    except (ZeroDivisionError, OverflowError, ValueError):
        raise ErroNumerilab("nao-finito", "A função não pôde ser avaliada em x = %r." % x, {"x": x})
    if not isinstance(y, (int, float)) or not math.isfinite(y):
        raise ErroNumerilab("nao-finito", "A função deu resultado não finito em x = %r." % x, {"x": x})
    return float(y)


class SomaCompensada:
    """Soma de Neumaier: mesma ordem e mesmas operações em Python e JavaScript."""

    def __init__(self):
        self.soma = 0.0
        self.comp = 0.0

    def somar(self, v):
        t = self.soma + v
        if abs(self.soma) >= abs(v):
            self.comp += (self.soma - t) + v
        else:
            self.comp += (v - t) + self.soma
        self.soma = t

    def total(self):
        return self.soma + self.comp

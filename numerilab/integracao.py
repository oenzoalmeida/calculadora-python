"""Integração numérica composta: trapézios e Simpson.

Com h = (b - a)/n, f contínua e:
- trapézios: erro = -(b-a)/12 · h² · f''(ξ), exige f ∈ C² em [a, b]; ordem 2;
- Simpson:   erro = -(b-a)/180 · h⁴ · f⁽⁴⁾(ξ), exige f ∈ C⁴ em [a, b]; ordem 4; n par.

Se f tem singularidade, salto ou derivada limitada de menor ordem, as ordens
acima NÃO valem (integrandos como sqrt(x) em 0 convergem mais devagar). A
estimativa de erro devolvida (do valor com n subintervalos) compara a regra com n
e 2n subintervalos (extrapolação de Richardson): E_n ≈ |I_2n - I_n|·2^p/(2^p - 1),
com p = 2 ou 4, e só vale sob as mesmas hipóteses de suavidade.
"""

import math

from ._util import (
    LIMITE_SUBINTERVALOS, SomaCompensada, avaliar_funcao, exigir_finito,
)
from .errors import ErroNumerilab


def _validar(a, b, n, par):
    a = exigir_finito(a, "a")
    b = exigir_finito(b, "b")
    if not a < b:
        raise ErroNumerilab("intervalo-invalido", "O intervalo precisa ter a < b.")
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ErroNumerilab("parametro-invalido", "O número de subintervalos precisa ser um inteiro positivo.")
    if par and n % 2 != 0:
        raise ErroNumerilab("parametro-invalido", "Simpson exige número par de subintervalos.")
    if n > LIMITE_SUBINTERVALOS:
        raise ErroNumerilab("limite-excedido", "O número de subintervalos não pode passar de %d." % LIMITE_SUBINTERVALOS)
    return a, b


def _trapezios(f, a, b, n):
    h = (b - a) / n
    s = SomaCompensada()
    s.somar((avaliar_funcao(f, a) + avaliar_funcao(f, b)) / 2)
    for i in range(1, n):
        s.somar(avaliar_funcao(f, a + i * h))
    return h * s.total()


def _simpson(f, a, b, n):
    h = (b - a) / n
    s = SomaCompensada()
    s.somar(avaliar_funcao(f, a))
    s.somar(avaliar_funcao(f, b))
    for i in range(1, n):
        s.somar((4 if i % 2 == 1 else 2) * avaliar_funcao(f, a + i * h))
    return h / 3 * s.total()


def trapezios(f, a, b, n=100):
    a, b = _validar(a, b, n, False)
    valor = _trapezios(f, a, b, n)
    avisos = []
    erro = None
    if 2 * n <= LIMITE_SUBINTERVALOS:
        erro = abs(_trapezios(f, a, b, 2 * n) - valor) * 4 / 3
    else:
        avisos.append("erro-nao-estimado-limite")
    if not math.isfinite(valor) or (erro is not None and not math.isfinite(erro)):
        raise ErroNumerilab("nao-finito", "A quadratura produziu um valor não finito.")
    return {"valor": valor, "n": n, "h": (b - a) / n, "ordem_teorica": 2,
            "erro_estimado": erro, "avaliacoes": n + 1, "avisos": avisos}


def simpson(f, a, b, n=100):
    a, b = _validar(a, b, n, True)
    valor = _simpson(f, a, b, n)
    avisos = []
    erro = None
    if 2 * n <= LIMITE_SUBINTERVALOS:
        erro = abs(_simpson(f, a, b, 2 * n) - valor) * 16 / 15
    else:
        avisos.append("erro-nao-estimado-limite")
    if not math.isfinite(valor) or (erro is not None and not math.isfinite(erro)):
        raise ErroNumerilab("nao-finito", "A quadratura produziu um valor não finito.")
    return {"valor": valor, "n": n, "h": (b - a) / n, "ordem_teorica": 4,
            "erro_estimado": erro, "avaliacoes": n + 1, "avisos": avisos}

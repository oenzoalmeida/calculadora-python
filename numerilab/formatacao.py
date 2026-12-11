"""Formatação numérica e comparação, independentes de qualquer interface.

A calculadora original (main.py) mantém o formato próprio dela. O NumeriLab usa
`formatar_numero`, com a mesma regra no JavaScript (web/numerilab/formatacao.js).
"""

import math
import struct
from decimal import ROUND_HALF_UP, Decimal, localcontext

from .errors import ErroNumerilab

EPS = 2.220446049250313e-16  # épsilon de máquina de binary64 (2^-52)


def formatar_numero(x, digitos=12, virgula=True):
    """Formata `x` com até `digitos` dígitos significativos.

    Regras (idênticas nas duas linguagens):
    - não finito: erro `nao-finito`;
    - -0 vira 0;
    - arredondamento do valor exato em decimal, metade para cima (módulo);
    - notação decimal quando o expoente fica entre -6 e 14, científica fora disso;
    - zeros finais removidos; vírgula como separador (virgula=True).
    """
    if not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(x):
        raise ErroNumerilab("nao-finito", "O valor não é um número finito.")
    x = float(x)
    if x == 0:
        return "0"
    sinal = "-" if x < 0 else ""
    with localcontext() as ctx:
        ctx.prec = 80
        d = Decimal(abs(x))
        expoente = d.adjusted()
        q = d.scaleb(-expoente).quantize(Decimal(1).scaleb(-(digitos - 1)), rounding=ROUND_HALF_UP)
        if q >= 10:  # 9,99...5 virou 10,00...
            expoente += 1
            q = q / 10
        mantissa = format(q, "f")
    digs = mantissa.replace(".", "")  # digitos significativos, sem ponto
    digs = digs[:digitos]
    if -6 <= expoente <= 14:
        if expoente >= 0:
            inteira = digs[: expoente + 1].ljust(expoente + 1, "0")
            frac = digs[expoente + 1:]
        else:
            inteira = "0"
            frac = "0" * (-expoente - 1) + digs
        frac = frac.rstrip("0")
        texto = inteira + ("." + frac if frac else "")
    else:
        frac = digs[1:].rstrip("0")
        texto = digs[0] + ("." + frac if frac else "") + "e" + ("+" if expoente >= 0 else "-") + str(abs(expoente))
    if virgula:
        texto = texto.replace(".", ",")
    return sinal + texto


def _bits(x):
    return struct.unpack(">q", struct.pack(">d", x))[0]


def distancia_ulp(a, b):
    """Distância entre a e b em ULPs (número de doubles entre os dois).

    Zero para valores idênticos (e para +0/-0). Infinito se algum não for finito.
    """
    if not (math.isfinite(a) and math.isfinite(b)):
        return math.inf
    ia, ib = _bits(float(a)), _bits(float(b))
    # mapeia a ordem dos bits para uma reta de inteiros monotônica
    if ia < 0:
        ia = -(1 << 63) - ia
    if ib < 0:
        ib = -(1 << 63) - ib
    return abs(ia - ib)


def comparar(obtido, esperado, rtol=1e-12, atol=0.0, ulp=None):
    """Concorda se |obtido - esperado| <= atol + rtol*|esperado| ou (opcional) se
    a distância em ULP é no máximo `ulp`. Valores discretos devem usar `==`.
    """
    if not (math.isfinite(obtido) and math.isfinite(esperado)):
        return obtido == esperado
    if abs(obtido - esperado) <= atol + rtol * abs(esperado):
        return True
    return ulp is not None and distancia_ulp(obtido, esperado) <= ulp

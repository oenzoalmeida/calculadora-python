"""Interpolação polinomial: Lagrange e Newton (diferenças divididas).

Os dois constroem o MESMO polinômio de grau n-1 que passa pelos n pontos
(unicidade do interpolador). Em aritmética exata os valores coincidem; em ponto
flutuante diferem por arredondamento, e o quanto difere depende dos nós e da
ordem das operações. Este módulo não afirma que um é mais estável que o outro:
o laboratório mede essa diferença contra referência de precisão alta.

Custo para n pontos: Lagrange (forma direta) O(n²) por avaliação; Newton
O(n²) para montar a tabela uma vez e O(n) por avaliação. O erro do interpolador
é f⁽ⁿ⁾(ξ)/n! · ∏(x - xᵢ), o que exige f ∈ Cⁿ; para nós igualmente espaçados e
certas funções (Runge) o erro cresce com n.
"""

import math

from ._util import LIMITE_PONTOS, exigir_finito
from .errors import ErroNumerilab


def _validar(xs, ys):
    if not isinstance(xs, (list, tuple)) or not isinstance(ys, (list, tuple)) or len(xs) != len(ys):
        raise ErroNumerilab("dimensao-invalida", "xs e ys precisam ter o mesmo tamanho.")
    n = len(xs)
    if n < 2:
        raise ErroNumerilab("dimensao-invalida", "A interpolação precisa de pelo menos 2 pontos.")
    if n > LIMITE_PONTOS:
        raise ErroNumerilab("limite-excedido", "O número de pontos não pode passar de %d." % LIMITE_PONTOS)
    xs = [exigir_finito(v, "x") for v in xs]
    ys = [exigir_finito(v, "y") for v in ys]
    for i in range(n):
        for j in range(i + 1, n):
            if xs[i] == xs[j]:
                raise ErroNumerilab("pontos-repetidos", "Os nós x[%d] e x[%d] são iguais (%r)." % (i, j, xs[i]),
                                    {"i": i, "j": j})
    return xs, ys


def _avisos(xs, x):
    avisos = []
    ordenados = sorted(xs)
    amplitude = ordenados[-1] - ordenados[0]
    menor = min(b - a for a, b in zip(ordenados, ordenados[1:]))
    if menor < 1e-12 * max(1.0, amplitude):
        avisos.append("nos-quase-repetidos")
    if x < ordenados[0] or x > ordenados[-1]:
        avisos.append("extrapolacao")
    if len(xs) >= 20:
        avisos.append("grau-alto")
    return avisos


def lagrange(xs, ys, x):
    xs, ys = _validar(xs, ys)
    x = exigir_finito(x, "x")
    n = len(xs)
    total = 0.0
    operacoes = 0
    for i in range(n):
        termo = ys[i]
        for j in range(n):
            if j != i:
                termo = termo * (x - xs[j]) / (xs[i] - xs[j])
                operacoes += 4
        total += termo
        operacoes += 1
    if not math.isfinite(total):
        raise ErroNumerilab("nao-finito", "A interpolação produziu um valor não finito.")
    return {"valor": total, "operacoes": operacoes, "avisos": _avisos(xs, x)}


def newton_diferencas_divididas(xs, ys, x):
    xs, ys = _validar(xs, ys)
    x = exigir_finito(x, "x")
    n = len(xs)
    coef = list(ys)
    operacoes = 0
    tabela = [list(ys)]
    for j in range(1, n):
        for i in range(n - 1, j - 1, -1):
            coef[i] = (coef[i] - coef[i - 1]) / (xs[i] - xs[i - j])
            operacoes += 3
        tabela.append(list(coef[j:]))
    valor = coef[n - 1]
    for i in range(n - 2, -1, -1):
        valor = valor * (x - xs[i]) + coef[i]
        operacoes += 3
    if not math.isfinite(valor) or not all(math.isfinite(v) for v in coef):
        raise ErroNumerilab("nao-finito", "A interpolação produziu um valor não finito.")
    return {"valor": valor, "coeficientes": coef, "operacoes": operacoes, "avisos": _avisos(xs, x)}


def nos_igualmente_espacados(a, b, n):
    a, b = exigir_finito(a, "a"), exigir_finito(b, "b")
    if not a < b or isinstance(n, bool) or not isinstance(n, int) or n < 2 or n > LIMITE_PONTOS:
        raise ErroNumerilab("parametro-invalido", "Use a < b e 2 <= n <= %d." % LIMITE_PONTOS)
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def nos_chebyshev(a, b, n):
    """Zeros de Chebyshev de primeira espécie mapeados para [a, b], em ordem crescente."""
    a, b = exigir_finito(a, "a"), exigir_finito(b, "b")
    if not a < b or isinstance(n, bool) or not isinstance(n, int) or n < 2 or n > LIMITE_PONTOS:
        raise ErroNumerilab("parametro-invalido", "Use a < b e 2 <= n <= %d." % LIMITE_PONTOS)
    meio, meia = (a + b) / 2, (b - a) / 2
    return [meio - meia * math.cos((2 * k + 1) * math.pi / (2 * n)) for k in range(n)]

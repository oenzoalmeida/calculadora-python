"""Operações básicas com matrizes e vetores (listas de listas / listas)."""

import math

from ._util import LIMITE_DIMENSAO, SomaCompensada, exigir_finito
from .errors import ErroNumerilab


def _como_matriz(A, nome="A"):
    if not isinstance(A, (list, tuple)) or len(A) == 0 or not all(isinstance(l, (list, tuple)) for l in A):
        raise ErroNumerilab("dimensao-invalida", "A matriz %s precisa ser uma lista de linhas." % nome)
    n = len(A[0])
    if n == 0 or any(len(l) != n for l in A):
        raise ErroNumerilab("dimensao-invalida", "Todas as linhas da matriz %s precisam ter o mesmo tamanho." % nome)
    if len(A) > LIMITE_DIMENSAO or n > LIMITE_DIMENSAO:
        raise ErroNumerilab("limite-excedido", "A dimensão não pode passar de %d." % LIMITE_DIMENSAO)
    return [[exigir_finito(v, nome) for v in l] for l in A]


def _como_vetor(v, nome="v"):
    if not isinstance(v, (list, tuple)) or len(v) == 0:
        raise ErroNumerilab("dimensao-invalida", "O vetor %s precisa ser uma lista não vazia." % nome)
    if len(v) > LIMITE_DIMENSAO:
        raise ErroNumerilab("limite-excedido", "O vetor não pode passar de %d elementos." % LIMITE_DIMENSAO)
    return [exigir_finito(x, nome) for x in v]


def _mesma_forma(A, B):
    if len(A) != len(B) or len(A[0]) != len(B[0]):
        raise ErroNumerilab("dimensao-invalida", "As matrizes precisam ter o mesmo número de linhas e colunas.")


def somar_matrizes(A, B):
    A, B = _como_matriz(A, "A"), _como_matriz(B, "B")
    _mesma_forma(A, B)
    return [[a + b for a, b in zip(la, lb)] for la, lb in zip(A, B)]


def subtrair_matrizes(A, B):
    A, B = _como_matriz(A, "A"), _como_matriz(B, "B")
    _mesma_forma(A, B)
    return [[a - b for a, b in zip(la, lb)] for la, lb in zip(A, B)]


def multiplicar_escalar(A, c):
    A = _como_matriz(A, "A")
    c = exigir_finito(c, "c")
    return [[c * a for a in l] for l in A]


def transposta(A):
    A = _como_matriz(A, "A")
    return [list(col) for col in zip(*A)]


def multiplicar_matrizes(A, B):
    A, B = _como_matriz(A, "A"), _como_matriz(B, "B")
    if len(A[0]) != len(B):
        raise ErroNumerilab("dimensao-invalida",
                            "O número de colunas de A (%d) precisa igualar o de linhas de B (%d)." % (len(A[0]), len(B)))
    Bt = transposta(B)
    C = []
    for la in A:
        linha = []
        for lb in Bt:
            s = SomaCompensada()
            for a, b in zip(la, lb):
                s.somar(a * b)
            v = s.total()
            if not math.isfinite(v):
                raise ErroNumerilab("nao-finito", "A multiplicação produziu um valor não finito.")
            linha.append(v)
        C.append(linha)
    return C


def matriz_vetor(A, v):
    A = _como_matriz(A, "A")
    v = _como_vetor(v)
    if len(A[0]) != len(v):
        raise ErroNumerilab("dimensao-invalida",
                            "A matriz tem %d colunas e o vetor tem %d elementos." % (len(A[0]), len(v)))
    r = []
    for l in A:
        s = SomaCompensada()
        for a, b in zip(l, v):
            s.somar(a * b)
        t = s.total()
        if not math.isfinite(t):
            raise ErroNumerilab("nao-finito", "O produto matriz-vetor produziu um valor não finito.")
        r.append(t)
    return r


def produto_escalar(u, v):
    u, v = _como_vetor(u, "u"), _como_vetor(v, "v")
    if len(u) != len(v):
        raise ErroNumerilab("dimensao-invalida", "Os vetores precisam ter o mesmo tamanho.")
    s = SomaCompensada()
    for a, b in zip(u, v):
        s.somar(a * b)
    r = s.total()
    if not math.isfinite(r):
        raise ErroNumerilab("nao-finito", "O produto escalar produziu um valor não finito.")
    return r


def norma_vetor(v, p=2):
    v = _como_vetor(v)
    if p == math.inf:
        return max(abs(x) for x in v)
    if p not in (1, 2):
        raise ErroNumerilab("parametro-invalido", "As normas disponíveis são 1, 2 e infinito.")
    if p == 1:
        return sum(abs(x) for x in v)
    return math.sqrt(produto_escalar(v, v))

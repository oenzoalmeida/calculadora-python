"""NumeriLab: núcleo matemático de referência (Python puro, sem dependências).

Este pacote não importa tkinter nem nenhuma interface. A calculadora original
(calculadora.py e main.py) continua intacta ao lado dele.
"""

from .errors import ErroNumerilab
from .formatacao import comparar, distancia_ulp, formatar_numero
from .parser import (
    avaliar,
    avaliar_expressao,
    compilar,
    criar_funcao,
    etapas,
    para_texto,
    tokenizar,
)
from .raizes import bissecao, falsa_posicao, newton, ordem_observada, secante
from .integracao import simpson, trapezios
from .interpolacao import (
    lagrange,
    newton_diferencas_divididas,
    nos_chebyshev,
    nos_igualmente_espacados,
)
from .algebra_linear import determinante, gauss_jordan, gauss_seidel, inversa, resolver_gauss
from .derivacao import derivada_numerica
from .matrizes import (
    matriz_vetor, multiplicar_escalar, multiplicar_matrizes, norma_vetor,
    produto_escalar, somar_matrizes, subtrair_matrizes, transposta,
)

__version__ = "0.1.0"

__all__ = [
    "ErroNumerilab",
    "comparar", "distancia_ulp", "formatar_numero",
    "avaliar", "avaliar_expressao", "compilar", "criar_funcao", "etapas",
    "para_texto", "tokenizar",
    "bissecao", "newton", "ordem_observada", "secante",
    "falsa_posicao",
    "simpson", "trapezios",
    "lagrange", "newton_diferencas_divididas", "nos_chebyshev",
    "nos_igualmente_espacados",
    "gauss_seidel",
    "gauss_jordan",
    "determinante",
    "inversa",
    "derivada_numerica",
    "somar_matrizes",
    "subtrair_matrizes",
    "multiplicar_matrizes",
    "multiplicar_escalar",
    "transposta",
    "matriz_vetor",
    "produto_escalar",
    "norma_vetor", "resolver_gauss",
]

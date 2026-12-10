"""Derivação numérica por diferenças finitas.

A diferença central tem erro de truncamento O(h²) e erro de arredondamento
O(eps/h), então existe um h ótimo perto de cbrt(eps)·max(1,|x|). As diferenças
progressiva e regressiva têm erro O(h) e servem perto de fronteiras do
domínio.

Duas armadilhas de ponto flutuante são diagnosticadas, nunca escondidas:

- Passo não representável: se x + h (ou x - h) coincide com x em double, os
  pontos de avaliação não são distintos e a diferença calculada não mede
  variação nenhuma. Ex.: h = 1e-20 em x = 1 dá x + h == x e a fórmula devolve
  0 para f(x) = x, cuja derivada é 1. Nesse caso a função levanta o erro
  `passo-nao-representavel` em vez de devolver um resultado enganoso.
- Cancelamento: quando a subtração do numerador perde quase todos os dígitos
  significativos, o resultado é dominado por arredondamento; o aviso
  `cancelamento-numerico` é emitido.

Estimativa de erro (Richardson, só no esquema central): com Δ = D(h/2) − D(h)
e truncamento O(h²), o erro da aproximação ORIGINAL D(h) é ≈ 4·|Δ|/3 e o da
aproximação REFINADA D(h/2) é ≈ |Δ|/3. A função devolve a refinada, então
`erro_estimado` é |Δ|/3, a estimativa coerente com o valor devolvido. Se o
refinamento h/2 colapsa na precisão de 64 bits, o valor fica D(h), o erro vem
None e o aviso `refinamento-indisponivel` é emitido.
"""

import math

from ._util import H_DIFERENCA_CENTRAL, avaliar_funcao, exigir_finito
from .errors import ErroNumerilab

METODOS = ("central", "progressiva", "regressiva")

EPS64 = 2.220446049250313e-16


def _diferenca(f, x, h, metodo):
    """Diferença finita; devolve (valor, numerador, escala dos valores de f)."""
    a = x if metodo == "progressiva" else x - h
    b = x if metodo == "regressiva" else x + h
    largura = b - a
    if not math.isfinite(largura):
        raise ErroNumerilab("nao-finito", "Os pontos ou a distância entre eles excedem a precisão de 64 bits.")
    fa, fb = avaliar_funcao(f, a), avaliar_funcao(f, b)
    return (fb - fa) / largura, fb - fa, max(abs(fa), abs(fb))


def _pontos_distintos(x, h, metodo):
    """Os pontos de avaliação precisam ser distintos de x na precisão usada."""
    if metodo in ("central", "progressiva") and x + h == x:
        return False
    if metodo in ("central", "regressiva") and x - h == x:
        return False
    return True


def derivada_numerica(f, x, metodo="central", h=None):
    """Primeira derivada de f em x. Devolve valor, passo, erro estimado e avisos.

    O valor devolvido é a aproximação refinada D(h/2) no esquema central (com
    `erro_estimado` coerente com ela) e D(h) nos esquemas unilaterais, cujo
    campo de erro vem None com o aviso correspondente.
    """
    x = exigir_finito(x, "x")
    if metodo not in METODOS:
        raise ErroNumerilab("parametro-invalido", "O método precisa ser central, progressiva ou regressiva.")
    if h is None:
        h = H_DIFERENCA_CENTRAL * max(1.0, abs(x))
    else:
        h = exigir_finito(h, "h")
        if h <= 0:
            raise ErroNumerilab("parametro-invalido", "O passo h precisa ser positivo.")
    if not _pontos_distintos(x, h, metodo):
        raise ErroNumerilab(
            "passo-nao-representavel",
            "O passo h = %r não é representável em x = %r: os pontos de avaliação coincidem em ponto "
            "flutuante de 64 bits e a diferença finita não mede variação (o menor passo distinguível "
            "nessa região é da ordem de %r). Aumente h." % (h, x, math.ulp(max(1.0, abs(x)))),
            {"x": x, "h": h})
    avisos = []
    valor, dif, escala = _diferenca(f, x, h, metodo)
    if not math.isfinite(valor):
        raise ErroNumerilab("nao-finito", "A diferença finita produziu um valor não finito.")
    erro = None
    if metodo == "central":
        if (not _pontos_distintos(x, h / 2, metodo)
                or x + h / 2 == x + h or x - h / 2 == x - h):
            avisos.append("refinamento-indisponivel")
        else:
            refinado, dif, escala = _diferenca(f, x, h / 2, metodo)
            if not math.isfinite(refinado):
                raise ErroNumerilab("nao-finito", "A diferença finita produziu um valor não finito.")
            erro = abs(refinado - valor) / 3
            if not math.isfinite(erro):
                raise ErroNumerilab("nao-finito", "A estimativa de Richardson excede a precisão de 64 bits.")
            valor = refinado
            if erro > 1e-6 * max(1.0, abs(valor)):
                avisos.append("erro-de-truncamento-alto")
    else:
        avisos.append("erro-de-truncamento-o-h")
    if escala > 0 and abs(dif) / escala < 8 * EPS64:
        avisos.append("cancelamento-numerico")
    return {"valor": valor, "erro_estimado": erro, "h": h, "metodo": metodo, "avisos": avisos}

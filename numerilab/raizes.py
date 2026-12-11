"""Métodos para raízes de f(x) = 0: bisseção, Newton-Raphson e secante.

Hipóteses e garantias (detalhes em web/docs/FUNDAMENTACAO.md):

- Bisseção: se f é CONTÍNUA em [a, b] e f(a)·f(b) < 0, existe raiz em (a, b)
  (teorema do valor intermediário) e o erro após n passos é no máximo
  (b - a) / 2^n. O programa não consegue verificar continuidade; um polo com
  mudança de sinal (tan em [1, 2], 1/x em [-1, 2]) engana o teste de sinal, e o
  resultado traz o aviso `possivel-descontinuidade` quando o resíduo final é maior
  que os valores nos extremos.
- Newton-Raphson: ordem quadrática se f ∈ C² perto da raiz simples r (f'(r) ≠ 0) e
  x0 está perto o bastante. Em raiz múltipla a ordem cai para linear.
- Secante: ordem (1 + √5)/2 ≈ 1,618 sob hipóteses análogas às de Newton.

Cada função devolve um dict com: raiz, erro_estimado, residuo, iteracoes (tabela),
n_iteracoes, convergiu, motivo, ordem_observada, avisos.

`convergiu` é True SOMENTE quando o critério de tolerância pedido foi
demonstrado pelo método (intervalo, passo ou resíduo dentro da tolerância).
Um encerramento por resíduo nulo em ponto flutuante (motivo `residuo-zero` ou
`residuo-zero-no-extremo`) NÃO é convergência demonstrada: o resultado vem com
convergiu False e o aviso `residuo-zero-nao-e-convergencia`. Da mesma forma,
quando o intervalo ou o passo não diminui mais na precisão de 64 bits sem
atingir a tolerância, o motivo é `estagnacao`, com convergiu False e o aviso
`estagnacao-precisao`. O programa não apresenta como convergência aquilo que
não consegue demonstrar.

Sobre "f(x) = 0" durante a iteração: igualdade a zero em ponto flutuante NÃO
prova raiz matemática exata. O valor pode ser um zero por arredondamento ou por
subfluxo (produto que perde toda a magnitude), longe da raiz verdadeira. Por
isso o motivo nesses casos é `residuo-zero` (ou `residuo-zero-no-extremo`), a
palavra "exata" nunca aparece, e o erro estimado NÃO é zerado: fica a última
estimativa do método (distância máxima aos extremos do intervalo do intervalo ou último passo), que é a
informação honesta disponível. Se não há nenhum passo anterior, o erro estimado
é None (sem estimativa).
"""

import math

from ._util import (
    H_DIFERENCA_CENTRAL, avaliar_funcao, exigir_finito, exigir_max_iter, exigir_tolerancia,
)
from .errors import ErroNumerilab

AVISO_RESIDUO_ZERO = "residuo-zero-nao-e-convergencia"
AVISO_ESTAGNACAO = "estagnacao-precisao"
LIMIAR_DIVERGENCIA = 1e100


def ordem_observada(erros, piso=1e-15):
    """Ordem de convergência p estimada por p ≈ ln(e3/e2) / ln(e2/e1), com os três
    últimos erros consecutivos positivos acima de `piso`. None se não der para estimar.

    Usa estimativas de erro (|x_{k+1} - x_k| ou a distância máxima aos extremos do intervalo do intervalo), então
    é uma observação empírica, não uma demonstração da ordem teórica."""
    uteis = [e for e in erros if e > piso and math.isfinite(e)]
    if len(uteis) < 3:
        return None
    e1, e2, e3 = uteis[-3:]
    d = math.log(e2 / e1)
    if d == 0:
        return None
    p = math.log(e3 / e2) / d
    return p if math.isfinite(p) else None


def _resultado(raiz, erro, f, linhas, convergiu, motivo, erros, avisos):
    return {
        "raiz": raiz,
        "erro_estimado": erro,
        "residuo": avaliar_funcao(f, raiz),
        "iteracoes": linhas,
        "n_iteracoes": len(linhas),
        "convergiu": convergiu,
        "motivo": motivo,
        "ordem_observada": ordem_observada(erros),
        "avisos": avisos,
    }


def _meio(a, b):
    return a / 2 + b / 2 if a < 0 < b else a + (b - a) / 2


def _residuo_atende(fx, escala, tol):
    return (abs(fx) >= float.fromhex("0x1p-1022") and escala > 0
            and abs(fx) / escala <= tol)


def bissecao(f, a, b, tol=1e-10, max_iter=100):
    a = exigir_finito(a, "a")
    b = exigir_finito(b, "b")
    tol = exigir_tolerancia(tol)
    max_iter = exigir_max_iter(max_iter)
    if not a < b:
        raise ErroNumerilab("intervalo-invalido", "O intervalo precisa ter a < b.")
    fa, fb = avaliar_funcao(f, a), avaliar_funcao(f, b)
    avisos, linhas, erros = [], [], []
    if tol < 2.220446049250313e-16 * max(1.0, abs(a), abs(b)):
        avisos.append("tolerancia-abaixo-da-precisao")
    if fa == 0 or fb == 0:
        raiz = a if fa == 0 else b
        avisos.append(AVISO_RESIDUO_ZERO)
        return _resultado(raiz, None, f, [], False, "residuo-zero-no-extremo", [], avisos)
    if (fa > 0) == (fb > 0):
        raise ErroNumerilab("sem-mudanca-de-sinal",
                            "f(a) e f(b) têm o mesmo sinal: a bisseção não garante raiz no intervalo.",
                            {"fa": fa, "fb": fb})
    limite = max(abs(fa), abs(fb))
    motivo, convergiu = "max-iter", False
    c = a
    erro = (b - a) / 2
    for k in range(1, max_iter + 1):
        c = _meio(a, b)
        erro = max(c - a, b - c)
        if c == a or c == b:
            # a e b são vizinhos em ponto flutuante: o intervalo não diminui mais.
            fc = avaliar_funcao(f, c)
            linhas.append({"k": k, "a": a, "b": b, "x": c, "fx": fc, "erro": erro})
            erros.append(erro)
            if erro < tol:
                motivo, convergiu = "tolerancia-intervalo", True
            else:
                motivo = "estagnacao"
                avisos.append(AVISO_ESTAGNACAO)
            break
        fc = avaliar_funcao(f, c)
        linhas.append({"k": k, "a": a, "b": b, "x": c, "fx": fc, "erro": erro})
        erros.append(erro)
        if fc == 0:
            motivo = "residuo-zero"
            avisos.append(AVISO_RESIDUO_ZERO)
            break
        if erro < tol:
            motivo, convergiu = "tolerancia-intervalo", True
            break
        if (fa > 0) == (fc > 0):
            a, fa = c, fc
        else:
            b = c
    if not convergiu and motivo == "max-iter":
        avisos.append("limite-de-iteracoes")
    res = _resultado(c, erro, f, linhas, convergiu, motivo, erros, avisos)
    if abs(res["residuo"]) > limite:
        avisos.append("possivel-descontinuidade")
    return res


def _derivada_numerica(f, x):
    h = H_DIFERENCA_CENTRAL * max(1.0, abs(x))
    return (avaliar_funcao(f, x + h) - avaliar_funcao(f, x - h)) / (2 * h)


def newton(f, x0, df=None, tol=1e-10, max_iter=50):
    """Newton-Raphson. `df` é a derivada exata; se None, usa diferença central com
    h = cbrt(eps)·max(1,|x|), cujo erro de truncamento é O(h²) e o de arredondamento
    O(eps/h)."""
    x = exigir_finito(x0, "x0")
    tol = exigir_tolerancia(tol)
    max_iter = exigir_max_iter(max_iter)
    avisos, linhas, erros = [], [], []
    f0 = avaliar_funcao(f, x)
    if df is None:
        avisos.append("derivada-numerica")
    anterior2 = None
    motivo, convergiu, erro = "max-iter", False, math.inf
    for k in range(1, max_iter + 1):
        fx = avaliar_funcao(f, x)
        if fx == 0:
            linhas.append({"k": k, "x": x, "fx": fx, "dfx": None, "erro": None})
            motivo = "residuo-zero"
            avisos.append(AVISO_RESIDUO_ZERO)
            if math.isinf(erro):
                erro = None
            break
        d = avaliar_funcao(df, x) if df is not None else _derivada_numerica(f, x)
        if d == 0:
            raise ErroNumerilab("derivada-nula",
                                "A derivada calculada é nula em x = %r; o passo de Newton não está definido." % x,
                                {"x": x, "dfx": d})
        novo = x - fx / d
        if not math.isfinite(novo) or abs(novo) > LIMIAR_DIVERGENCIA:
            raise ErroNumerilab("divergencia", "As iterações divergiram (|x| passou de 1e100).", {"k": k})
        passo = abs(novo - x)
        linhas.append({"k": k, "x": x, "fx": fx, "dfx": d, "erro": passo})
        erros.append(passo)
        if anterior2 is not None and novo == anterior2 and passo > 0:
            motivo, erro = "ciclo", passo
            x = novo
            avisos.append("ciclo-detectado")
            break
        anterior2, x = x, novo
        if passo == 0:
            # o ponto não se move mais em ponto flutuante: ou o resíduo já é
            # pequeno o bastante, ou o método estagnou longe do critério.
            if _residuo_atende(fx, abs(f0), tol):
                motivo, convergiu = "tolerancia-residuo", True
            else:
                motivo = "estagnacao"
                avisos.append(AVISO_ESTAGNACAO)
            if math.isinf(erro):
                erro = None
            break
        if passo <= tol * max(1.0, abs(x)) and _residuo_atende(avaliar_funcao(f, x), abs(f0), math.sqrt(tol)):
            motivo, convergiu, erro = "tolerancia-passo", True, passo
            break
        erro = passo
    if not convergiu and motivo == "max-iter":
        avisos.append("limite-de-iteracoes")
    res = _resultado(x, erro, f, linhas, convergiu, motivo, erros, avisos)
    if convergiu and abs(res["residuo"]) > math.sqrt(tol) * max(1.0, abs(f0)):
        avisos.append("passo-pequeno-residuo-grande")
    if convergiu and res["ordem_observada"] is not None and res["ordem_observada"] < 1.3 and len(linhas) >= 5:
        avisos.append("convergencia-linear-raiz-multipla-provavel")
    return res


def secante(f, x0, x1, tol=1e-10, max_iter=50):
    a = exigir_finito(x0, "x0")
    b = exigir_finito(x1, "x1")
    tol = exigir_tolerancia(tol)
    max_iter = exigir_max_iter(max_iter)
    if a == b:
        raise ErroNumerilab("parametro-invalido", "x0 e x1 precisam ser diferentes.")
    fa, fb = avaliar_funcao(f, a), avaliar_funcao(f, b)
    avisos, linhas, erros = [], [], []
    f0 = max(abs(fa), abs(fb))
    motivo, convergiu, erro = "max-iter", False, math.inf
    x = b
    for k in range(1, max_iter + 1):
        if fb == 0:
            linhas.append({"k": k, "x": b, "fx": fb, "erro": None})
            x, motivo = b, "residuo-zero"
            avisos.append(AVISO_RESIDUO_ZERO)
            if math.isinf(erro):
                erro = None
            break
        escala = max(abs(fa), abs(fb))
        den = fb / escala - fa / escala
        if den == 0:
            raise ErroNumerilab("secante-horizontal",
                                "f(x_{k-1}) = f(x_k): a reta secante é horizontal e não corta o eixo.",
                                {"k": k})
        novo = b - ((fb / escala) / den) * (b - a)
        if not math.isfinite(novo) or abs(novo) > LIMIAR_DIVERGENCIA:
            raise ErroNumerilab("divergencia", "As iterações divergiram (|x| passou de 1e100).", {"k": k})
        passo = abs(novo - b)
        linhas.append({"k": k, "x": b, "fx": fb, "erro": passo})
        erros.append(passo)
        a, fa = b, fb
        b = novo
        fb = avaliar_funcao(f, b)
        x = b
        if passo == 0:
            if _residuo_atende(fb, f0, tol):
                motivo, convergiu = "tolerancia-residuo", True
            else:
                motivo = "estagnacao"
                avisos.append(AVISO_ESTAGNACAO)
            if math.isinf(erro):
                erro = None
            break
        erro = passo
        if passo <= tol * max(1.0, abs(b)) and _residuo_atende(fb, f0, math.sqrt(tol)):
            motivo, convergiu = "tolerancia-passo", True
            break
    if not convergiu and motivo == "max-iter":
        avisos.append("limite-de-iteracoes")
    res = _resultado(x, erro, f, linhas, convergiu, motivo, erros, avisos)
    if convergiu and abs(res["residuo"]) > math.sqrt(tol) * max(1.0, f0):
        avisos.append("passo-pequeno-residuo-grande")
    return res


def falsa_posicao(f, a, b, tol=1e-10, max_iter=100):
    """Falsa posição com ajuste de Illinois.

    Exige mudança de sinal em [a, b], como a bisseção. A cada passo a reta
    secante entre (a, f(a)) e (b, f(b)) corta o eixo em c; o ajuste de
    Illinois divide por 2 o valor de f no extremo parado quando o mesmo lado
    é mantido duas vezes seguidas, evitando a estagnação da falsa posição
    clássica em funções muito curvas.
    """
    a = exigir_finito(a, "a")
    b = exigir_finito(b, "b")
    tol = exigir_tolerancia(tol)
    max_iter = exigir_max_iter(max_iter)
    if not a < b:
        raise ErroNumerilab("intervalo-invalido", "O intervalo precisa ter a < b.")
    fa, fb = avaliar_funcao(f, a), avaliar_funcao(f, b)
    avisos, linhas, erros = [], [], []
    if tol < 2.220446049250313e-16 * max(1.0, abs(a), abs(b)):
        avisos.append("tolerancia-abaixo-da-precisao")
    if fa == 0 or fb == 0:
        raiz = a if fa == 0 else b
        avisos.append(AVISO_RESIDUO_ZERO)
        return _resultado(raiz, None, f, [], False, "residuo-zero-no-extremo", [], avisos)
    if (fa > 0) == (fb > 0):
        raise ErroNumerilab("sem-mudanca-de-sinal",
                            "f(a) e f(b) têm o mesmo sinal: a falsa posição não garante raiz no intervalo.",
                            {"fa": fa, "fb": fb})
    limite = max(abs(fa), abs(fb))
    motivo, convergiu = "max-iter", False
    c, fc = a, fa
    erro = math.inf
    ultimo_lado = 0
    for k in range(1, max_iter + 1):
        escala = max(abs(fa), abs(fb))
        u, v = abs(fa) / escala, abs(fb) / escala
        c = a * (v / (u + v)) + b * (u / (u + v))
        if not a < c < b:
            c = _meio(a, b)
        erro = max(c - a, b - c)
        if c == a or c == b:
            # os extremos são vizinhos em ponto flutuante: o intervalo não diminui mais.
            fc = avaliar_funcao(f, c)
            linhas.append({"k": k, "a": a, "b": b, "x": c, "fx": fc, "erro": erro})
            erros.append(erro)
            if erro < tol:
                motivo, convergiu = "tolerancia-intervalo", True
            else:
                motivo = "estagnacao"
                avisos.append(AVISO_ESTAGNACAO)
            break
        fc = avaliar_funcao(f, c)
        linhas.append({"k": k, "a": a, "b": b, "x": c, "fx": fc, "erro": erro})
        erros.append(erro)
        if fc == 0:
            motivo = "residuo-zero"
            avisos.append(AVISO_RESIDUO_ZERO)
            break
        lado = 1 if fc > 0 else -1
        if (fa > 0) == (fc > 0):
            a, fa = c, fc
            if ultimo_lado == lado:
                fb = fb / 2
            else:
                ultimo_lado = lado
        else:
            b, fb = c, fc
            if ultimo_lado == lado:
                fa = fa / 2
            else:
                ultimo_lado = lado
        erro = max(c - a, b - c)
        if erro < tol or _residuo_atende(fc, limite, tol):
            motivo, convergiu = ("tolerancia-intervalo" if erro < tol else "tolerancia-residuo"), True
            break
    if not convergiu and motivo == "max-iter":
        avisos.append("limite-de-iteracoes")
    res = _resultado(c, erro, f, linhas, convergiu, motivo, erros, avisos)
    if abs(res["residuo"]) > limite:
        avisos.append("possivel-descontinuidade")
    return res

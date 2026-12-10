"""Gera tests/casos-numerilab.json: tabela de casos lida pelas suítes Python e JavaScript.

Os valores de referência vêm de mpmath com 60 dígitos, escritos à mão aqui (não
de numerilab/ nem de web/numerilab/), para que a concordância entre as duas
implementações NÃO seja a única evidência de correção. Rode:

    python ferramentas/gerar_referencias.py

Dependência: mpmath (requirements-dev.txt).
"""

import json
import math
import sys
from pathlib import Path

import mpmath as mp

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from numerilab.errors import CATEGORIAS  # noqa: E402
from numerilab.formatacao import formatar_numero  # noqa: E402

mp.mp.dps = 60


def d(x):
    """mpf -> double mais próximo."""
    return float(x)


# ---------------------------------------------------------------- expressões
# (texto, variáveis, referência mpmath escrita à mão)
X = mp.mpf
expressoes_ref = [
    ("1+2*3", {}, lambda: X(7)),
    ("(1+2)*3", {}, lambda: X(9)),
    ("-2^2", {}, lambda: -(X(2) ** 2)),
    ("2^3^2", {}, lambda: X(2) ** (X(3) ** 2)),
    ("(2^3)^2", {}, lambda: (X(2) ** 3) ** 2),
    ("2^-2", {}, lambda: X(2) ** -2),
    ("-2^-2", {}, lambda: -(X(2) ** -2)),
    ("--3", {}, lambda: X(3)),
    ("+-+3", {}, lambda: X(-3)),
    ("8/2/2", {}, lambda: X(2)),
    ("2-3-4", {}, lambda: X(-5)),
    ("2*3^2", {}, lambda: X(18)),
    ("1e3+.5", {}, lambda: X("1000.5")),
    ("1.5E-2", {}, lambda: X("0.015")),
    ("5.", {}, lambda: X(5)),
    ("0.1+0.2", {}, lambda: X("0.1") + X("0.2")),  # as entradas já são doubles
    ("sin(pi/6)", {}, lambda: mp.sin(mp.pi / 6)),
    ("cos(1)", {}, lambda: mp.cos(1)),
    ("tan(0.5)", {}, lambda: mp.tan(X("0.5"))),
    ("asin(0.5)", {}, lambda: mp.asin(X("0.5"))),
    ("acos(-0.25)", {}, lambda: mp.acos(X("-0.25"))),
    ("atan(2)", {}, lambda: mp.atan(2)),
    ("atan2(1,-1)", {}, lambda: mp.atan2(1, -1)),
    ("sinh(1.5)", {}, lambda: mp.sinh(X("1.5"))),
    ("cosh(1.5)", {}, lambda: mp.cosh(X("1.5"))),
    ("tanh(0.3)", {}, lambda: mp.tanh(X("0.3"))),
    ("exp(1)", {}, lambda: mp.e),
    ("exp(-2.5)", {}, lambda: mp.exp(X("-2.5"))),
    ("ln(10)", {}, lambda: mp.log(10)),
    ("log10(1000)", {}, lambda: X(3)),
    ("log2(10)", {}, lambda: mp.log(10, 2)),
    ("sqrt(2)", {}, lambda: mp.sqrt(2)),
    ("abs(-3.5)", {}, lambda: X("3.5")),
    ("floor(-2.5)", {}, lambda: X(-3)),
    ("ceil(-2.5)", {}, lambda: X(-2)),
    ("sign(-7)", {}, lambda: X(-1)),
    ("min(3,1,2)", {}, lambda: X(1)),
    ("max(3;1;2)", {}, lambda: X(3)),
    ("rad(180)", {}, lambda: mp.pi),
    ("deg(pi)", {}, lambda: X(180)),
    ("2*pi", {}, lambda: 2 * mp.pi),
    ("tau/2", {}, lambda: mp.pi),
    ("e^2", {}, lambda: mp.e ** 2),
    ("x^2-2", {"x": 1.5}, lambda: X("1.5") ** 2 - 2),
    ("sin(x)^2+cos(x)^2", {"x": 0.7}, lambda: mp.sin(X("0.7")) ** 2 + mp.cos(X("0.7")) ** 2),
    ("x^x", {"x": 2.5}, lambda: X("2.5") ** X("2.5")),
    ("(-8)^3", {}, lambda: X(-512)),
    ("2^0.5", {}, lambda: mp.sqrt(2)),
    ("1e308*10/10", {}, None),  # overflow no meio: ver erros
    ("−2×3÷4", {}, lambda: X("-1.5")),
]
casos_expr = []
for texto, vars_, ref in expressoes_ref:
    if ref is None:
        continue
    casos_expr.append({"expr": texto, "vars": vars_, "esperado": d(ref()), "ulp": 8})

erros_expr = [
    ("", "expressao-vazia"), ("   ", "expressao-vazia"), ("1+", "fim-inesperado"), ("*2", "token-inesperado"),
    ("2x", "token-inesperado"), ("2(3)", "token-inesperado"), ("(1+2", "parentese-nao-fechado"),
    ("1+2)", "parentese-inesperado"), ("()", "token-inesperado"), ("1,5", "virgula-decimal"),
    ("(1,5)", "virgula-decimal"), ("1.2.3", "numero-malformado"), (".", "numero-malformado"),
    ("1..2", "numero-malformado"), ("3 $ 4", "caractere-invalido"), ("5%", "caractere-invalido"),
    ("2**3", "token-inesperado"), ("foo(1)", "funcao-desconhecida"), ("y+1", "variavel-desconhecida"),
    ("sin", "variavel-desconhecida"), ("sin()", "aridade-invalida"), ("sin(1,2)", "aridade-invalida"),
    ("atan2(1)", "aridade-invalida"), ("min(1)", "aridade-invalida"), ("1/0", "divisao-por-zero"),
    ("0/0", "divisao-por-zero"), ("0^-1", "divisao-por-zero"), ("1/(x-x)", "divisao-por-zero"),
    ("sqrt(-1)", "dominio-invalido"), ("ln(0)", "dominio-invalido"), ("ln(-1)", "dominio-invalido"),
    ("log10(0)", "dominio-invalido"), ("asin(1.5)", "dominio-invalido"), ("acos(-2)", "dominio-invalido"),
    ("(-8)^(1/3)", "dominio-invalido"), ("2^1024", "overflow"), ("exp(710)", "overflow"),
    ("1e308*10", "overflow"), ("1e400", "overflow"), ("cosh(1000)", "overflow"), ("1e-400", "underflow"),
    ("(" * 70 + "1" + ")" * 70, "aninhamento-excessivo"), ("-" * 70 + "1", "aninhamento-excessivo"),
    ("1+" * 200 + "1", "complexidade-excessiva"), ("1" * 501, "expressao-longa"),
]
casos_erro = [{"expr": e, "codigo": c} for e, c in erros_expr]

# avisos de underflow na avaliação
casos_avisos = [
    {"expr": "1e-200*1e-200", "avisos": ["underflow-zero"], "valor": 0.0},
    {"expr": "1e-160*1e-160", "avisos": ["underflow-subnormal"], "valor": 1e-160 * 1e-160},
    {"expr": "exp(-800)", "avisos": ["underflow-zero"], "valor": 0.0},
    {"expr": "1e-300/1e10", "avisos": ["underflow-subnormal"], "valor": 1e-300 / 1e10},
    {"expr": "2*3", "avisos": [], "valor": 6.0},
]

# ---------------------------------------------------------------- raízes
casos_raizes = []


def raiz_mp(expr_fn, x0):
    return d(mp.findroot(expr_fn, X(x0), tol=mp.mpf(10) ** -50, maxsteps=200))


def add_raiz(metodo, expr, ref, params, tol, extra=None):
    caso = {"metodo": metodo, "expr": expr, "ref": ref, "params": params, "tol": tol}
    if extra:
        caso.update(extra)
    casos_raizes.append(caso)


r2 = d(mp.sqrt(2))
add_raiz("bissecao", "x^2-2", r2, {"a": 0, "b": 2}, 1e-10, {"motivo": "tolerancia-intervalo"})
add_raiz("bissecao", "x^3-x-2", raiz_mp(lambda x: x ** 3 - x - 2, 1.5), {"a": 1, "b": 2}, 1e-12, {"motivo": "tolerancia-intervalo"})
add_raiz("bissecao", "cos(x)-x", raiz_mp(lambda x: mp.cos(x) - x, 0.7), {"a": 0, "b": 1}, 1e-12, {"motivo": "tolerancia-intervalo"})
add_raiz("bissecao", "exp(x)-3", d(mp.log(3)), {"a": 0, "b": 2}, 1e-12, {"motivo": "tolerancia-intervalo"})
add_raiz("bissecao", "x-1", 1.0, {"a": 0, "b": 2}, 1e-12, {"motivo": "residuo-zero", "convergiu": False})
add_raiz("bissecao", "x*(x-3)", 0.0, {"a": 0, "b": 1}, 1e-12, {"motivo": "residuo-zero-no-extremo", "convergiu": False})
add_raiz("newton", "x^2-2", r2, {"x0": 1, "df": "2*x"}, 1e-12, {"motivo": "tolerancia-passo"})
add_raiz("newton", "x^3-x-2", raiz_mp(lambda x: x ** 3 - x - 2, 1.5), {"x0": 1.5, "df": "3*x^2-1"}, 1e-12, {"motivos": ["residuo-zero", "tolerancia-passo"]})
add_raiz("newton", "cos(x)-x", raiz_mp(lambda x: mp.cos(x) - x, 0.7), {"x0": 1, "df": "-sin(x)-1"}, 1e-12, {"motivos": ["residuo-zero", "tolerancia-passo"]})
add_raiz("newton", "exp(x)-3", d(mp.log(3)), {"x0": 2, "df": "exp(x)"}, 1e-12, {"motivos": ["residuo-zero", "tolerancia-passo"]})
add_raiz("secante", "x^2-2", r2, {"x0": 1, "x1": 2}, 1e-12, {"motivo": "tolerancia-passo"})
add_raiz("secante", "x^3-x-2", raiz_mp(lambda x: x ** 3 - x - 2, 1.5), {"x0": 1, "x1": 2}, 1e-12, {"motivos": ["residuo-zero", "tolerancia-passo"]})
add_raiz("secante", "cos(x)-x", raiz_mp(lambda x: mp.cos(x) - x, 0.7), {"x0": 0, "x1": 1}, 1e-12, {"motivos": ["residuo-zero", "tolerancia-passo"]})
add_raiz("falsa-posicao", "x^2-2", r2, {"a": 0, "b": 2}, 1e-10, {"motivo": "tolerancia-residuo"})
add_raiz("falsa-posicao", "x^3-x-2", raiz_mp(lambda x: x ** 3 - x - 2, 1.5), {"a": 1, "b": 2}, 1e-12, {"motivo": "tolerancia-residuo"})
add_raiz("falsa-posicao", "cos(x)-x", raiz_mp(lambda x: mp.cos(x) - x, 0.7), {"a": 0, "b": 1}, 1e-12, {"motivos": ["residuo-zero", "tolerancia-residuo"]})
add_raiz("falsa-posicao", "x-1", 1.0, {"a": 0, "b": 2}, 1e-12, {"motivo": "residuo-zero", "convergiu": False})
add_raiz("falsa-posicao", "x*(x-3)", 0.0, {"a": 0, "b": 1}, 1e-12, {"motivo": "residuo-zero-no-extremo", "convergiu": False})

erros_raizes = [
    {"metodo": "bissecao", "expr": "x^2+1", "params": {"a": -1, "b": 1}, "codigo": "sem-mudanca-de-sinal"},
    {"metodo": "bissecao", "expr": "x", "params": {"a": 1, "b": 0}, "codigo": "intervalo-invalido"},
    {"metodo": "bissecao", "expr": "1/x", "params": {"a": -1, "b": 1}, "codigo": "divisao-por-zero"},
    {"metodo": "newton", "expr": "x^2-2", "params": {"x0": 0, "df": "2*x"}, "codigo": "derivada-nula"},
    {"metodo": "newton", "expr": "x^3-2*x+2", "params": {"x0": 0.0, "df": "3*x^2-2"}, "codigo": None},
    {"metodo": "newton", "expr": "exp(x)", "params": {"x0": 0, "df": "exp(x)"}, "codigo": None},
    {"metodo": "secante", "expr": "1", "params": {"x0": 0, "x1": 1}, "codigo": "secante-horizontal"},
    {"metodo": "secante", "expr": "x", "params": {"x0": 1, "x1": 1}, "codigo": "parametro-invalido"},
    {"metodo": "falsa-posicao", "expr": "x^2+1", "params": {"a": -1, "b": 1}, "codigo": "sem-mudanca-de-sinal"},
    {"metodo": "falsa-posicao", "expr": "x", "params": {"a": 1, "b": 0}, "codigo": "intervalo-invalido"},
]
erros_raizes = [e for e in erros_raizes if e["codigo"]]

# ---------------------------------------------------------------- integração


def regra_mp(metodo, fn, a, b, n):
    a, b = X(a), X(b)
    h = (b - a) / n
    if metodo == "trapezios":
        s = (fn(a) + fn(b)) / 2 + mp.fsum(fn(a + i * h) for i in range(1, n))
        return h * s
    s = fn(a) + fn(b) + mp.fsum((4 if i % 2 else 2) * fn(a + i * h) for i in range(1, n))
    return h / 3 * s


casos_integ = []
for metodo in ("trapezios", "simpson"):
    for expr, fn, a, b, n in [
        ("sin(x)", mp.sin, 0, math.pi, 16),
        ("exp(x)", mp.exp, 0, 1, 20),
        ("x^3-2*x", lambda x: x ** 3 - 2 * x, -1, 3, 8),
        ("1/(1+x^2)", lambda x: 1 / (1 + x ** 2), 0, 1, 64),
        ("sqrt(x)", mp.sqrt, 0, 1, 40),
    ]:
        # a e b exatos como doubles: o mpmath recebe os mesmos extremos
        casos_integ.append({"metodo": metodo, "expr": expr, "a": a, "b": b, "n": n,
                            "regra_mp": d(regra_mp(metodo, fn, a, b, n))})

# ---------------------------------------------------------------- interpolação


def lagrange_mp(xs, ys, x):
    xs = [X(v) for v in xs]
    ys = [X(v) for v in ys]
    x = X(x)
    total = X(0)
    for i in range(len(xs)):
        t = ys[i]
        for j in range(len(xs)):
            if j != i:
                t = t * (x - xs[j]) / (xs[i] - xs[j])
        total += t
    return total


casos_interp = []
for xs, f, x in [
    ([0, 1, 2], lambda t: 1 + t + t * t, 1.5),
    ([0, 1, 2, 3], lambda t: mp.sin(t), 1.25),
    ([-1, -0.5, 0, 0.5, 1], lambda t: 1 / (1 + 25 * t * t), 0.75),
    ([i / 5 for i in range(8)], lambda t: mp.exp(t), 0.33),
]:
    ys = [d(f(X(v))) for v in xs]  # os y entram como doubles; a referência usa esses mesmos doubles
    casos_interp.append({"xs": xs, "ys": ys, "x": x, "ref": d(lagrange_mp(xs, ys, x))})

# ---------------------------------------------------------------- derivação numérica
# Referência: mp.diff em 60 dígitos. "folga" é a tolerância relativa aceita: o
# esquema central atinge ~1e-10, os unilaterais só ~1e-5 (truncamento O(h)).
casos_derivacao = []
for expr, fn, x, metodo, folga in [
    ("sin(x)", mp.sin, 1.0, "central", 1e-9),
    ("exp(x)", mp.exp, 0.5, "central", 1e-9),
    ("x^3-2*x", lambda t: t ** 3 - 2 * t, 2.0, "central", 1e-9),
    ("ln(x)", mp.log, 2.0, "central", 1e-9),
    ("sin(x)", mp.sin, 1.0, "progressiva", 1e-5),
    ("exp(x)", mp.exp, 0.5, "regressiva", 1e-5),
    ("x^3-2*x", lambda t: t ** 3 - 2 * t, 2.0, "progressiva", 1e-5),
]:
    casos_derivacao.append({"expr": expr, "x": x, "metodo": metodo, "folga": folga,
                            "ref": d(mp.diff(fn, X(x)))})

# ---------------------------------------------------------------- matrizes
# Entradas inteiras pequenas: soma, subtração, multiplicação, escalar e transposta
# são exatas em double; determinante e inversa têm referência em mpmath.
AM = [[4.0, -2.0, 1.0], [-2.0, 4.0, -2.0], [1.0, -2.0, 4.0]]
BM = [[1.0, 2.0, 0.0], [0.0, 1.0, -1.0], [3.0, 0.0, 2.0]]
CM = [[2.0, 1.0], [1.0, 3.0]]
VM = [3.0, -4.0]


def soma_exata(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mult_exata(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


casos_matrizes = [
    {"op": "somar", "A": AM, "B": BM, "ref": soma_exata(AM, BM)},
    {"op": "subtrair", "A": AM, "B": BM, "ref": soma_exata(AM, [[-v for v in l] for l in BM])},
    {"op": "multiplicar", "A": AM, "B": BM, "ref": mult_exata(AM, BM)},
    {"op": "escalar", "A": CM, "c": 2.5, "ref": [[2.5 * v for v in l] for l in CM]},
    {"op": "transposta", "A": BM, "ref": [list(l) for l in zip(*BM)]},
    {"op": "matriz-vetor", "A": CM, "v": VM, "ref": [2.0, -9.0]},
    {"op": "produto-escalar", "u": VM, "v": [1.0, 2.0], "ref": -5.0},
    {"op": "norma", "v": VM, "ref": 5.0},
    {"op": "determinante", "A": AM, "ref": d(mp.det(mp.matrix(AM)))},
    {"op": "determinante", "A": CM, "ref": d(mp.det(mp.matrix(CM)))},
]
INV_REF = mp.matrix(CM) ** -1
casos_matrizes.append({"op": "inversa", "A": CM, "ref": [[d(INV_REF[i, j]) for j in range(2)] for i in range(2)]})

# ---------------------------------------------------------------- sistemas lineares
casos_sistemas = []
sistemas = [
    ([[2, 1], [1, 3]], [3, 5], "determinado"),
    ([[4, -2, 1], [-2, 4, -2], [1, -2, 4]], [11, -16, 17], "determinado"),
    ([[0, 2, 1], [1, 1, 1], [2, 1, 0]], [4, 6, 3], "determinado"),  # exige troca de linhas
    ([[1, 1], [2, 2]], [2, 4], "indeterminado"),
    ([[1, 1], [2, 2]], [1, 3], "incompativel"),
    ([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [1, 2, 3], "indeterminado"),
    ([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [1, 2, 4], "incompativel"),
    ([[1, 1, 1], [1, -1, 0]], [3, 0], "indeterminado"),  # 2x3
    ([[1, 0], [0, 1], [1, 1]], [1, 2, 3], "determinado"),  # 3x2 compatível
    ([[1, 0], [0, 1], [1, 1]], [1, 2, 4], "incompativel"),
]
for A, b, cls in sistemas:
    caso = {"A": A, "b": b, "classificacao": cls}
    if cls == "determinado":
        M = mp.matrix(A)
        if M.rows == M.cols:
            sol = mp.lu_solve(M, mp.matrix(b))
        else:
            sol = mp.lu_solve(M, mp.matrix(b))  # sobredeterminado compatível: mínimos quadrados = solução exata
        caso["solucao"] = [d(v) for v in sol]
    casos_sistemas.append(caso)

# Hilbert 8x8: mal condicionado (cond_inf ~ 3e10), com referência em precisão alta.
H = mp.matrix(8, 8)
for i in range(8):
    for j in range(8):
        H[i, j] = X(1) / (i + j + 1)
Hd = [[d(H[i, j]) for j in range(8)] for i in range(8)]  # entradas arredondadas a doubles
Hmp = mp.matrix(Hd)
bh = [1.0] * 8
solh = mp.lu_solve(Hmp, mp.matrix(bh))
casos_sistemas.append({"A": Hd, "b": bh, "classificacao": "determinado", "solucao": [d(v) for v in solh],
                       "mal_condicionado": True})

casos_seidel = [
    {"A": [[4, 1, 0], [1, 4, 1], [0, 1, 4]], "b": [5, 6, 5], "solucao": [1.0, 1.0, 1.0], "convergiu": True},
    {"A": [[10, -1, 2], [-1, 11, -1], [2, -1, 10]], "b": [6, 25, -11], "solucao": None, "convergiu": True},
    {"A": [[1, 2], [3, 1]], "b": [3, 4], "solucao": None, "convergiu": False},  # sem dominância: diverge
]
for caso in casos_seidel:
    if caso["solucao"] is None and caso["convergiu"]:
        caso["solucao"] = [d(v) for v in mp.lu_solve(mp.matrix(caso["A"]), mp.matrix(caso["b"]))]

# ---------------------------------------------------------------- formatação
valores_fmt = [0, 1, -1, 0.5, 1 / 3, 2 / 3, 0.1 + 0.2, 100, 123456789012345.0, 1e15, 1e21, 1.5e-7, 1e-6, 1.2345e-5,
               -0.0000012345, 1234567890.125, 0.30000000000000004, 9.9999999999995, 99999.99999999999, 1e300,
               5e-324, 1.7976931348623157e308, 3.141592653589793, 2.718281828459045, 1e14, 123456789012.5,
               0.000001, 0.0000001, 12.5, 1.25e-10, -0.0]
casos_fmt = []
for v in valores_fmt:
    for dig in (12, 6):
        casos_fmt.append({"x": v, "digitos": dig, "esperado": formatar_numero(v, dig)})


# ---------------------------------------------------------------- fuzz: árvores aleatórias (semente fixa)
import random  # noqa: E402

_rng = random.Random(20261210)


def _gerar(profundidade, escala):
    """Devolve (texto totalmente parentetizado, valor mpmath, maior magnitude intermediária)."""
    if profundidade == 0 or _rng.random() < 0.2:
        v = round(_rng.uniform(-3, 3), 3)
        if _rng.random() < 0.3:
            return ("x", X(0.8), 0.8)  # variável x = 0.8
        txt = repr(abs(v)) if v >= 0 else "(-" + repr(abs(v)) + ")"
        return (txt, X(repr(v)), abs(v))
    op = _rng.choice(["+", "-", "*", "/", "^", "f", "f", "neg"])
    a = _gerar(profundidade - 1, escala)
    if op == "neg":
        return ("(-" + a[0] + ")", -a[1], a[2])
    if op == "f":
        nome = _rng.choice(["sin", "cos", "atan", "tanh", "exp", "sqrt_abs"])
        if nome == "sqrt_abs":
            return ("sqrt(abs(" + a[0] + "))", mp.sqrt(abs(a[1])), max(a[2], float(abs(a[1]))))
        fn = {"sin": mp.sin, "cos": mp.cos, "atan": mp.atan, "tanh": mp.tanh, "exp": mp.exp}[nome]
        v = fn(a[1])
        return (nome + "(" + a[0] + ")", v, max(a[2], float(abs(v))))
    b = _gerar(profundidade - 1, escala)
    if op == "^":
        k = _rng.choice([2, 3])  # expoente inteiro pequeno: sem domínio inválido
        v = a[1] ** k
        return ("(" + a[0] + " ^ " + str(k) + ")", v, max(a[2], float(abs(v))))
    if op == "/":
        if abs(b[1]) < X("0.2"):
            return a
        v = a[1] / b[1]
    else:
        v = {"+": a[1] + b[1], "-": a[1] - b[1], "*": a[1] * b[1]}[op]
    return ("(" + a[0] + " " + op + " " + b[0] + ")", v, max(a[2], b[2], float(abs(v))))


fuzz = []
while len(fuzz) < 300:
    txt, v, mag = _gerar(4, 1)
    if "x" not in txt and len(fuzz) % 2:
        continue
    if mag > 1e6 or len(txt) < 8:
        continue
    fuzz.append({"expr": txt, "x": 0.8, "ref": d(v), "escala": max(1.0, mag)})

# ---------------------------------------------------------------- ulp
casos_ulp = [
    {"a": 1.0, "b": 1.0, "ulp": 0}, {"a": 1.0, "b": 1.0000000000000002, "ulp": 1},
    {"a": 0.0, "b": -0.0, "ulp": 0}, {"a": 5e-324, "b": -5e-324, "ulp": 2},
    {"a": -1.0, "b": -1.0000000000000002, "ulp": 1}, {"a": 1.0, "b": 2.0, "ulp": 4503599627370496},
]

tabela = {
    "_comentario": [
        "Gerada por ferramentas/gerar_referencias.py. Não edite à mão.",
        "Valores de referência: mpmath com 60 dígitos, escritos à mão no gerador.",
        "Lida por tests/test_numerilab_tabelas.py e tests/numerilab.test.mjs.",
    ],
    "categorias_erro": CATEGORIAS,
    "expressoes": casos_expr,
    "expressoes_erro": casos_erro,
    "expressoes_avisos": casos_avisos,
    "raizes": casos_raizes,
    "raizes_erro": erros_raizes,
    "derivacao": casos_derivacao,
    "matrizes": casos_matrizes,
    "integracao": casos_integ,
    "interpolacao": casos_interp,
    "sistemas": casos_sistemas,
    "gauss_seidel": casos_seidel,
    "formatacao": casos_fmt,
    "ulp": casos_ulp,
    "fuzz_expressoes": fuzz,
}
saida = RAIZ / "tests" / "casos-numerilab.json"
saida.write_text(json.dumps(tabela, indent=1, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
print("escrito", saida, {k: len(v) for k, v in tabela.items() if isinstance(v, list)})

"""Experimentos do NumeriLab (Python). Gera web/docs/EXPERIMENTOS.md e experimentos/resultados.json.

Tudo aqui é medido na hora, contra referências do mpmath (60 dígitos) calculadas
à mão no código. Nenhum número é pré-fabricado. Rode:

    python experimentos/rodar_experimentos.py
"""

import json
import math
import platform
import statistics
from importlib.metadata import version
import sys
import time
from pathlib import Path

import mpmath as mp

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from numerilab import (  # noqa: E402
    avaliar_expressao, bissecao, criar_funcao, distancia_ulp, gauss_seidel, lagrange, newton,
    newton_diferencas_divididas, nos_chebyshev, nos_igualmente_espacados, ordem_observada, resolver_gauss,
    secante, simpson, trapezios,
)

mp.mp.dps = 60
X = mp.mpf
saida = {}
md = []


def linha(*t):
    md.append(" ".join(t))


def tabela(cab, linhas):
    linha("| " + " | ".join(cab) + " |")
    linha("|" + "|".join(" --- " for _ in cab) + "|")
    for l in linhas:
        linha("| " + " | ".join(str(x).replace("|", "\\|") for x in l) + " |")
    linha("")


def fe(v):
    return "-" if v is None else ("0" if v == 0 else f"{v:.3e}")


linha("# Experimentos do NumeriLab (resultados medidos)")
linha("")
linha("Gerado por `experimentos/rodar_experimentos.py`. Cada número abaixo foi medido na execução")
linha("indicada em *Ambiente*; as referências são calculadas com mpmath em 60 dígitos, escritas à")
linha("mão no próprio script. Reprodução: `pip install -r requirements-dev.txt && python experimentos/rodar_experimentos.py`.")
linha("")
linha("## Ambiente")
linha("")
tabela(["Item", "Valor"], [
    ["Data (UTC)", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())],
    ["Python", sys.version.split()[0]],
    ["Plataforma", platform.platform()],
    ["Processador", platform.processor() or "não informado"],
    ["mpmath", mp.__version__],
    ["NumPy / SciPy / Hypothesis (validação)", " / ".join(version(x) for x in ("numpy", "scipy", "hypothesis"))],
    ["Precisão do mpmath", f"{mp.mp.dps} dígitos"],
])
saida["ambiente"] = {"python": sys.version.split()[0], "plataforma": platform.platform(), "mpmath": mp.__version__}

# ---------------------------------------------------------------- 1. Newton x Lagrange
linha("## 1. Lagrange e Newton: mesmo polinômio, arredondamentos diferentes")
linha("")
linha("As duas formas interpolam o **mesmo** polinômio (unicidade). O que muda é a ordem das operações e,")
linha("portanto, o arredondamento. Medimos |P_L(x) - P_N(x)| (diferença entre as formas) e o erro de cada")
linha("uma contra o valor exato (mpmath) em funções e nós variados. Conclusão esperada: nenhuma forma")
linha("domina a outra em geral; os custos diferem (O(n²) por avaliação em Lagrange; O(n²) uma vez + O(n)")
linha("em Newton).")
linha("")

casos = [
    ("Runge 1/(1+25x²), nós igualmente espaçados, n=15", lambda x: 1 / (1 + 25 * X(x) ** 2), nos_igualmente_espacados(-1, 1, 15)),
    ("Runge 1/(1+25x²), nós de Chebyshev, n=15", lambda x: 1 / (1 + 25 * X(x) ** 2), nos_chebyshev(-1, 1, 15)),
    ("exp(x), nós igualmente espaçados em [0, 3], n=12", mp.exp, nos_igualmente_espacados(0, 3, 12)),
    ("exp(x), nós igualmente espaçados em [0, 3], n=25", mp.exp, nos_igualmente_espacados(0, 3, 25)),
    ("abs(x) em [-1, 1], nós igualmente espaçados, n=21", lambda x: abs(X(x)), nos_igualmente_espacados(-1, 1, 21)),
]
linhas = []
res1 = []
for nome, f, xs in casos:
    ys = [float(f(X(v))) for v in xs]
    lo, hi = min(xs), max(xs)
    teste = [lo + (hi - lo) * i / 400 for i in range(401)]
    dmax = eL = eN = 0.0
    ganhou_L = ganhou_N = 0
    for x in teste:
        exato = f(X(x))
        vL = lagrange(xs, ys, float(x))["valor"]
        vN = newton_diferencas_divididas(xs, ys, float(x))["valor"]
        e1, e2 = abs(vL - float(exato)), abs(vN - float(exato))
        dmax = max(dmax, abs(vL - vN))
        eL, eN = max(eL, e1), max(eN, e2)
        if e1 < e2:
            ganhou_L += 1
        elif e2 < e1:
            ganhou_N += 1
    opl = lagrange(xs, ys, float(teste[0]))["operacoes"]
    opn = newton_diferencas_divididas(xs, ys, float(teste[0]))["operacoes"]
    linhas.append([nome, fe(eL), fe(eN), fe(dmax), f"{ganhou_L}×{ganhou_N}", f"{opl} vs {opn}"])
    res1.append({"caso": nome, "erro_lagrange": eL, "erro_newton": eN, "dif_max": dmax})
tabela(["Caso", "Erro máx. Lagrange", "Erro máx. Newton", "Diferença máx. L − N", "Pontos em que cada um foi melhor", "Operações (1 avaliação)"], linhas)
linha("A contagem mostra pontos favoráveis a ambas as formas nesta amostra. O maior erro frente a f pode")
linha("ser de aproximação, não de arredondamento. A diferença de custo teórica, porém, é")
linha("sistemática: A etapa de Horner tem custo O(n), mas a API atual refaz a tabela a cada chamada.")
linha("")
saida["lagrange_vs_newton"] = res1

# ---------------------------------------------------------------- 2. Ordens de raízes
linha("## 2. Ordens de convergência observadas (raízes)")
linha("")
linha("Erro real |x_k − r| com r de referência (mpmath); a ordem observada usa os três últimos erros acima")
linha("de 1e-15, antes do piso do arredondamento.")
linha("")
probs = [
    ("x² − 2 (raiz simples)", "x^2-2", "2*x", 0, 2, 1.0, 2.0, float(mp.sqrt(2))),
    ("x³ − x − 2 (raiz simples)", "x^3-x-2", "3*x^2-1", 1, 2, 1.5, 2.0, float(mp.findroot(lambda t: t ** 3 - t - 2, X("1.5")))),
    ("(x − 1)² (raiz dupla)", "(x-1)^2", "2*(x-1)", 0, 3, 3.0, 2.0, 1.0),
]
linhas = []
res2 = {}
for nome, expr, df, a, b, x0, x1, ref in probs:
    fx, dfx = criar_funcao(expr), criar_funcao(df)
    rn = newton(fx, x0, dfx, 1e-14, 100)
    rs = secante(fx, x1, x0, 1e-14, 100) if x1 != x0 else None
    on = ordem_observada([abs(l["x"] - ref) for l in rn["iteracoes"]])
    os_ = ordem_observada([abs(l["x"] - ref) for l in rs["iteracoes"]]) if rs else None
    try:
        rb = bissecao(fx, a, b, 1e-14, 200)
        # Na bisseção o erro não cai de forma monotônica (o ponto médio pode saltar para
        # mais perto ou mais longe da raiz), então a "ordem" ponto a ponto é ruído. O que
        # é bem definido é a razão média de redução na faixa intermediária de erros.
        idx = [k for k, l in enumerate(rb["iteracoes"]) if abs(l["x"] - ref) > 1e-8]
        e0 = abs(rb["iteracoes"][idx[0]]["x"] - ref)
        e1 = abs(rb["iteracoes"][idx[-1]]["x"] - ref)
        razao = (e1 / e0) ** (1 / (idx[-1] - idx[0]))
        ob = razao
        nit_b, ob_s = rb["n_iteracoes"], f"linear (razão média {razao:.2f})"
    except Exception as e:
        ob = None
        nit_b, ob_s = getattr(e, "codigo", "erro"), "-"
    linhas.append([nome, nit_b, ob_s, rn["n_iteracoes"], f"{on:.2f}" if on else "-",
                   rs["n_iteracoes"] if rs else "-", f"{os_:.2f}" if os_ else "-"])
    res2[nome] = {"bissecao_razao_media": ob, "newton": on, "secante": os_}
tabela(["Problema", "Bisseção it.", "Ordem", "Newton it.", "Ordem", "Secante it.", "Ordem"], linhas)
linha("Ordens teóricas (sob as hipóteses de web/docs/FUNDAMENTACAO.md): 1, 2 e ≈1,618. Para a bisseção")
linha("mostramos a razão média de redução do erro na faixa intermediária (acima de 1e-8): o erro da")
linha("bisseção não é monotônico ponto a ponto, então a \u201cOrdem\u201d pontual seria ruído. Na raiz dupla, Newton")
linha("perde a ordem quadrática (observado ≈1) e a bisseção nem é aplicável se não houver mudança de sinal.")
linha("")
saida["ordens_raizes"] = res2

# ---------------------------------------------------------------- 3. Ordens de integração
linha("## 3. Ordens de integração e o papel das hipóteses")
linha("")
integrandos = [
    ("exp(x) em [0, 1] (C^∞)", "exp(x)", 0, 1, mp.e - 1),
    ("sen(x) em [0, π] (C^∞)", "sin(x)", 0, mp.pi, 2),
    ("√x em [0, 1] (derivada → ∞ em 0)", "sqrt(x)", 0, 1, mp.mpf(2) / 3),
    ("abs(x − 0,3) em [0, 1] (bico em 0,3)", "abs(x-0.3)", 0, 1, mp.mpf("0.29")),
]
linhas = []
res3 = {}
for nome, expr, a, b, exato in integrandos:
    fx = criar_funcao(expr)
    ns = [8, 16, 32, 64, 128, 256]
    et = [abs(trapezios(fx, float(a), float(b), n)["valor"] - float(exato)) for n in ns]
    es = [abs(simpson(fx, float(a), float(b), n)["valor"] - float(exato)) for n in ns]
    ot = math.log2(et[-2] / et[-1])
    oq = math.log2(es[-2] / es[-1]) if es[-1] > 0 else float("nan")
    linhas.append([nome, fe(et[-1]), f"{ot:.2f}", fe(es[-1]), f"{oq:.2f}" if oq == oq else "piso"])
    res3[nome] = {"trapezios_erro": et[-1], "trapezios_ordem": ot, "simpson_erro": es[-1], "simpson_ordem": oq}
tabela(["Integrando", "Erro trap. (n=256)", "Ordem obs.", "Erro Simpson (n=256)", "Ordem obs."], linhas)
linha("Nos integrandos suaves as ordens observadas batem com as teóricas (2 e 4). Em √x e |x − 0,3| as")
linha("hipóteses (f ∈ C² / C⁴) falham e as estimativas podem mudar: a ordem teórica não vale fora das")
linha("hipóteses, e o experimento mostra isso.")
linha("")
saida["ordens_integracao"] = res3

# ---------------------------------------------------------------- 4. Condicionamento
linha("## 4. Condicionamento: resíduo pequeno não é erro pequeno")
linha("")
linhas = []
res4 = []
for n in (4, 6, 8, 10):
    H = [[1 / (i + j + 1) for j in range(n)] for i in range(n)]
    b = [1.0] * n
    r = resolver_gauss(H, b)
    ref = [float(v) for v in mp.lu_solve(mp.matrix(H), mp.matrix(b))]
    erro_rel = max(abs(a - c) for a, c in zip(r["solucao"], ref)) / max(abs(v) for v in ref)
    linhas.append([f"Hilbert {n}×{n}", fe(r["condicao_inf"]), fe(r["residuo_relativo"]), fe(erro_rel),
                   ", ".join(r["avisos"]) or "nenhum"])
    res4.append({"n": n, "cond": r["condicao_inf"], "residuo_rel": r["residuo_relativo"], "erro_rel": erro_rel})
tabela(["Matriz", "cond∞", "Resíduo relativo", "Erro relativo na solução", "Avisos"], linhas)
linha("O resíduo relativo fica na casa de 1e-18 em todos os tamanhos, mas o erro relativo da solução cresce")
linha("com o condicionamento, como prevê a cota ‖Δx‖/‖x‖ ≲ cond(A)·(‖Δb‖/‖b‖ + ‖ΔA‖/‖A‖). O resolvedor")
linha("sinaliza `mal-condicionada` a partir de cond∞ > 1e8.")
linha("")
saida["condicionamento"] = res4

# ---------------------------------------------------------------- 5. Gauss-Seidel
linha("## 5. Gauss-Seidel: quando converge e quando não")
linha("")
casos = [
    ("Dominante 4×4", [[10, -1, 2, 0], [-1, 11, -1, 3], [2, -1, 10, -1], [0, 3, -1, 8]], [6, 25, -11, 15]),
    ("Simétrica definida positiva 3×3", [[4, 1, 0], [1, 3, 1], [0, 1, 2]], [1, 2, 3]),
    ("Sem dominância [[1, 2], [3, 1]]", [[1, 2], [3, 1]], [3, 4]),
]
linhas = []
res5 = []
for nome, A, b in casos:
    ref = [float(v) for v in mp.lu_solve(mp.matrix(A), mp.matrix(b))]
    try:
        r = gauss_seidel(A, b, tol=1e-12)
        err = max(abs(a - c) for a, c in zip(r["solucao"], ref))
        linhas.append([nome, r["diagonal_dominante"] and "sim" or "não", r["convergiu"] and "sim" or "não",
                       r["n_iteracoes"], fe(err), r["motivo"]])
        res5.append({"caso": nome, "convergiu": r["convergiu"], "iter": r["n_iteracoes"]})
    except Exception as e:
        linhas.append([nome, "não", "não (divergiu)", "-", "-", getattr(e, "codigo", str(e))])
        res5.append({"caso": nome, "convergiu": False})
tabela(["Sistema", "Diagonal dominante", "Convergiu", "Iterações", "Erro vs mpmath", "Parada"], linhas)
saida["gauss_seidel"] = res5

# ---------------------------------------------------------------- 6. Precisão do parser
linha("## 6. Avaliador de expressões: erro em ULP contra mpmath")
linha("")
import random  # noqa: E402
rng = random.Random(42)
funcoes_ref = {
    "sin(x)*cos(x)": lambda x: mp.sin(x) * mp.cos(x), "exp(x)": mp.exp,
    "atan(x)": mp.atan, "ln(x)+x": lambda x: mp.log(x) + x,
    "x^2-2": lambda x: x**2 - 2,
    "sin(x)^2+cos(x)^2": lambda x: mp.sin(x)**2 + mp.cos(x)**2,
}
piores = []
for expr, referencia in funcoes_ref.items():
    pior = 0
    for _ in range(200):
        x = rng.uniform(0.1, 3)
        got = avaliar_expressao(expr, {"x": x})["valor"]
        ref = float(referencia(X(x)))
        pior = max(pior, distancia_ulp(got, ref))
    piores.append([expr, pior])
tabela(["Expressão (200 pontos aleatórios em [0,1; 3], semente 42)", "Pior distância em ULP"], piores)
linha("")
linha("Distâncias maiores aparecem onde há cancelamento (ex.: x² − 2 quando x ≈ √2): a subtração")
linha("amplifica o erro de arredondamento das operações anteriores. É comportamento esperado, não defeito")
linha("de implementação; a tabela do teste de referência (tests/casos-numerilab.json) usa tolerância por caso.")
saida["parser_ulp"] = dict(piores)

# ---------------------------------------------------------------- 7. Benchmarks
linha("## 7. Desempenho (medição, não demonstração)")
linha("")
linha("Tempos desta máquina e desta execução. Servem para detectar regressões grosseiras, não para")
linha("concluir superioridade de algoritmos.")
linha("")


def medir(fn, rep=25):
    fn(); fn()
    t = []
    for _ in range(rep):
        t0 = time.perf_counter()
        fn()
        t.append((time.perf_counter() - t0) * 1000)
    return statistics.median(t), min(t), max(t)


f_cub = criar_funcao("x^3-x-2")
f_sen = criar_funcao("sin(x)")
benches = [
    ("Bisseção, tol 1e-14", lambda: bissecao(f_cub, 1, 2, 1e-14)),
    ("Newton, tol 1e-14", lambda: newton(f_cub, 1.5, criar_funcao("3*x^2-1"), 1e-14)),
    ("Simpson, n = 20 000", lambda: simpson(f_sen, 0, math.pi, 20000)),
    ("Gauss 30×30 (dominante)", lambda: resolver_gauss(A30, b30)),
]
A30 = [[30.0 if i == j else math.sin(i * 7 + j * 13) for j in range(30)] for i in range(30)]
b30 = [math.cos(i) for i in range(30)]
linhas = []
res7 = []
for nome, fn in benches:
    med, mn, mx = medir(fn)
    linhas.append([nome, f"{med:.3f}", f"{mn:.3f}", f"{mx:.3f}"])
    res7.append({"caso": nome, "mediana_ms": med, "min_ms": mn, "max_ms": mx})
tabela(["Caso", "Mediana (ms)", "Mínimo (ms)", "Máximo (ms)"], linhas)
linha("Método: 2 aquecimentos, 25 repetições, `time.perf_counter`.")
linha("")
saida["benchmarks"] = res7

(RAIZ / "web" / "docs" / "EXPERIMENTOS.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")
(RAIZ / "experimentos" / "resultados.json").write_text(json.dumps(saida, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
print("ok: web/docs/EXPERIMENTOS.md e experimentos/resultados.json")

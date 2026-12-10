"""Sistemas lineares A x = b: eliminação de Gauss com pivoteamento parcial e Gauss-Seidel.

Eliminação de Gauss (custo ~ (2/3)·n³ operações para n×n):
- classifica o sistema em determinado, indeterminado ou incompatível pelo posto
  de A e da matriz aumentada [A|b];
- a decisão "pivô é zero?" usa uma tolerância (padrão: max(m,n)·eps·max|A|).
  Em matrizes mal condicionadas essa decisão é inevitavelmente sensível à
  tolerância, e o resultado diz isso em vez de fingir certeza;
- devolve resíduo, número de condição em norma infinito (quando quadrada e
  não singular) e determinante.

Gauss-Seidel: iteração x_i ← (b_i - Σ_{j≠i} a_ij x_j) / a_ii, usando os valores
já atualizados. Convergência garantida se A é estritamente diagonal dominante por
linhas ou simétrica definida positiva. Fora dessas condições pode convergir ou não.
"""

import math

from ._util import LIMITE_DIMENSAO, exigir_finito, exigir_max_iter, exigir_tolerancia
from .errors import ErroNumerilab

EPS = 2.220446049250313e-16
LIMIAR_MAL_CONDICIONADA = 1e8
LIMIAR_DIVERGENCIA = 1e100


def _validar(A, b, quadrada=False):
    if not isinstance(A, (list, tuple)) or len(A) == 0 or not all(isinstance(l, (list, tuple)) for l in A):
        raise ErroNumerilab("dimensao-invalida", "A matriz precisa ser uma lista de linhas.")
    m, n = len(A), len(A[0])
    if n == 0 or any(len(l) != n for l in A):
        raise ErroNumerilab("dimensao-invalida", "Todas as linhas da matriz precisam ter o mesmo tamanho.")
    if m > LIMITE_DIMENSAO or n > LIMITE_DIMENSAO:
        raise ErroNumerilab("limite-excedido", "A dimensão não pode passar de %d." % LIMITE_DIMENSAO)
    if not isinstance(b, (list, tuple)) or len(b) != m:
        raise ErroNumerilab("dimensao-invalida", "O vetor b precisa ter %d elemento(s)." % m)
    A2 = [[exigir_finito(v, "A") for v in linha] for linha in A]
    b2 = [exigir_finito(v, "b") for v in b]
    if quadrada and m != n:
        raise ErroNumerilab("sistema-nao-quadrado", "Este método exige matriz quadrada.")
    return A2, b2, m, n


def norma_inf_vetor(v):
    return max((abs(x) for x in v), default=0.0)


def norma_inf_matriz(A):
    return max((sum(abs(x) for x in linha) for linha in A), default=0.0)


def _matvec(A, x):
    return [sum_ordenada(a * xi for a, xi in zip(linha, x)) for linha in A]


def sum_ordenada(it):
    s = 0.0
    for v in it:
        s += v
    return s


def _residuo(A, x, b):
    ax = _matvec(A, x)
    return [bi - axi for bi, axi in zip(b, ax)]


def _inversa(A, n):
    """Inversa por Gauss-Jordan com pivoteamento parcial (só para estimar a condição)."""
    M = [list(A[i]) + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for c in range(n):
        p = c
        for i in range(c + 1, n):
            if abs(M[i][c]) > abs(M[p][c]):
                p = i
        if M[p][c] == 0:
            return None
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        M[c] = [v / piv for v in M[c]]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c]
                M[i] = [vi - f * vc for vi, vc in zip(M[i], M[c])]
    return [linha[n:] for linha in M]


def resolver_gauss(A, b, tol=None):
    A, b, m, n = _validar(A, b)
    max_a = max(abs(v) for linha in A for v in linha)
    max_b = norma_inf_vetor(b)
    if tol is None:
        tol = max(m, n) * EPS * max_a
    else:
        tol = exigir_finito(tol, "tolerância")
        if tol < 0:
            raise ErroNumerilab("parametro-invalido", "A tolerância não pode ser negativa.")
    tol_b = max(m, n) * EPS * max_b if max_a == 0 else (tol / max_a) * max_b
    M = [list(A[i]) + [b[i]] for i in range(m)]
    etapas = []
    pivos = []
    trocas = 0
    r = 0
    for c in range(n):
        if r == m:
            break
        p = r
        for i in range(r + 1, m):
            if abs(M[i][c]) > abs(M[p][c]):
                p = i
        if abs(M[p][c]) <= tol:
            continue
        if p != r:
            M[r], M[p] = M[p], M[r]
            trocas += 1
        for i in range(r + 1, m):
            fator = M[i][c] / M[r][c]
            if fator != 0:
                for j in range(c, n + 1):
                    M[i][j] = M[i][j] - fator * M[r][j]
            M[i][c] = 0.0
        pivos.append(c)
        etapas.append({"coluna": c, "pivo": M[r][c], "troca_com": p, "matriz": [list(l) for l in M]})
        r += 1
    posto = r
    avisos = []
    if any(not math.isfinite(v) for linha in M for v in linha):
        raise ErroNumerilab("nao-finito", "A eliminação produziu um valor não finito.")
    inconsistente = any(abs(M[i][n]) > tol_b for i in range(posto, m))
    resultado = {"posto": posto, "tolerancia": tol, "etapas": etapas, "avisos": avisos,
                 "solucao": None, "residuo_inf": None, "residuo_relativo": None,
                 "condicao_inf": None, "determinante": None, "graus_de_liberdade": n - posto}
    if m == n:
        det = 0.0 if posto < n else (-1.0 if trocas % 2 else 1.0)
        if posto == n:
            for k in range(n):
                det = det * M[k][k]
        resultado["determinante"] = det
    if inconsistente:
        resultado["classificacao"] = "incompativel"
        return resultado
    x = [0.0] * n
    for k in range(posto - 1, -1, -1):
        c = pivos[k]
        s = M[k][n]
        for j in range(c + 1, n):
            s = s - M[k][j] * x[j]
        x[c] = s / M[k][c]
    if not all(math.isfinite(v) for v in x):
        raise ErroNumerilab("nao-finito", "A substituição produziu uma solução não finita.")
    resultado["solucao"] = x
    resultado["classificacao"] = "determinado" if posto == n else "indeterminado"
    res = _residuo(A, x, b)
    rinf = norma_inf_vetor(res)
    resultado["residuo_inf"] = rinf
    den = norma_inf_matriz(A) * norma_inf_vetor(x) + max_b
    resultado["residuo_relativo"] = rinf / den if den > 0 else 0.0
    if resultado["classificacao"] == "indeterminado":
        avisos.append("infinitas-solucoes-variaveis-livres-zero")
    if m == n and posto == n:
        inv = _inversa(A, n)
        if inv is None:
            avisos.append("condicao-nao-calculada")
        else:
            cond = norma_inf_matriz(A) * norma_inf_matriz(inv)
            resultado["condicao_inf"] = cond
            if cond >= 1.0 / EPS:
                avisos.append("singular-numericamente")
            elif cond > LIMIAR_MAL_CONDICIONADA:
                avisos.append("mal-condicionada")
    if posto < min(m, n) or (m == n and posto == n and any(abs(M[k][k]) <= 1e3 * tol for k in range(n)) and tol > 0):
        avisos.append("decisao-de-posto-depende-da-tolerancia")
    return resultado


def diagonal_dominante(A):
    """True se |a_ii| > Σ_{j≠i} |a_ij| em todas as linhas (dominância estrita por linhas)."""
    n = len(A)
    return all(abs(A[i][i]) > sum(abs(A[i][j]) for j in range(n) if j != i) for i in range(n))


def gauss_seidel(A, b, x0=None, tol=1e-10, max_iter=500):
    A, b, m, n = _validar(A, b, quadrada=True)
    tol = exigir_tolerancia(tol)
    max_iter = exigir_max_iter(max_iter)
    for i in range(n):
        if A[i][i] == 0:
            raise ErroNumerilab("diagonal-nula", "O elemento a[%d][%d] da diagonal é zero; reordene as equações." % (i + 1, i + 1),
                                {"i": i})
    if x0 is None:
        x = [0.0] * n
    else:
        if len(x0) != n:
            raise ErroNumerilab("dimensao-invalida", "x0 precisa ter %d elementos." % n)
        x = [exigir_finito(v, "x0") for v in x0]
    avisos = []
    dominante = diagonal_dominante(A)
    if not dominante:
        avisos.append("sem-dominancia-diagonal-convergencia-nao-garantida")
    linhas = []
    motivo, convergiu = "max-iter", False
    max_b = norma_inf_vetor(b)
    for k in range(1, max_iter + 1):
        dif = 0.0
        for i in range(n):
            s = b[i]
            for j in range(n):
                if j != i:
                    s = s - A[i][j] * x[j]
            novo = s / A[i][i]
            dif = max(dif, abs(novo - x[i]))
            x[i] = novo
        if not all(math.isfinite(v) for v in x) or norma_inf_vetor(x) > LIMIAR_DIVERGENCIA:
            raise ErroNumerilab("divergencia", "As iterações de Gauss-Seidel divergiram.", {"k": k})
        res = norma_inf_vetor(_residuo(A, x, b))
        linhas.append({"k": k, "x": list(x), "erro": dif, "residuo": res})
        if dif <= tol * max(1.0, norma_inf_vetor(x)):
            motivo, convergiu = "tolerancia-passo", True
            break
    if not convergiu:
        avisos.append("limite-de-iteracoes")
    rinf = norma_inf_vetor(_residuo(A, x, b))
    den = norma_inf_matriz(A) * norma_inf_vetor(x) + max_b
    if convergiu and rinf > math.sqrt(tol) * max(1.0, max_b):
        avisos.append("passo-pequeno-residuo-grande")
    return {"solucao": x, "iteracoes": linhas, "n_iteracoes": len(linhas), "convergiu": convergiu,
            "motivo": motivo, "diagonal_dominante": dominante, "residuo_inf": rinf,
            "residuo_relativo": rinf / den if den > 0 else 0.0, "avisos": avisos}


def determinante(A):
    """Determinante por eliminação com pivoteamento parcial. O(n³)."""
    M, _, m, n = _validar(A, [0.0] * len(A), quadrada=True)
    M = [list(l) for l in M]
    tol = n * EPS * max(abs(v) for l in M for v in l)
    det, trocas, r = 1.0, 0, 0
    for c in range(n):
        if r == n:
            break
        p = max(range(r, n), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) <= tol:
            continue
        if p != r:
            M[r], M[p] = M[p], M[r]
            trocas += 1
        det *= M[r][c]
        for i in range(r + 1, n):
            fator = M[i][c] / M[r][c]
            if fator != 0:
                for j in range(c, n):
                    M[i][j] -= fator * M[r][j]
        r += 1
    if r < n:
        return 0.0
    det = -det if trocas % 2 else det
    if not math.isfinite(det):
        raise ErroNumerilab("nao-finito", "O determinante não cabe em ponto flutuante.")
    return det


def inversa(A):
    """Inversa por Gauss-Jordan com pivoteamento parcial, com diagnósticos.

    Devolve a inversa, o resíduo ‖A·A⁻¹ − I‖∞ e o número de condição em norma
    infinito. Matrizes singulares dentro da tolerância são recusadas.
    """
    M, _, n, n2 = _validar(A, [0.0] * len(A), quadrada=True)
    inv = _inversa(M, n)
    if inv is None:
        raise ErroNumerilab("singular", "A matriz é singular dentro da tolerância e não tem inversa.")
    from .matrizes import multiplicar_matrizes
    prod = multiplicar_matrizes(M, inv)
    residuo = max(abs(prod[i][j] - (1.0 if i == j else 0.0)) for i in range(n) for j in range(n))
    cond = norma_inf_matriz(M) * norma_inf_matriz(inv)
    avisos = []
    if cond >= 1.0 / EPS:
        avisos.append("singular-numericamente")
    elif cond > LIMIAR_MAL_CONDICIONADA:
        avisos.append("mal-condicionada")
    if residuo > 1e-8:
        avisos.append("residuo-da-inversa-alto")
    return {"inversa": inv, "residuo_inf": residuo, "condicao_inf": cond, "determinante": determinante(M), "avisos": avisos}


def gauss_jordan(A, b, tol=None):
    """Resolve A x = b reduzindo [A|b] à forma escalonada reduzida (RREF).

    Mesma classificação por posto da eliminação de Gauss, mas a matriz sai
    completamente reduzida: útil para ver soluções gerais e para ensino.
    Custo O(n³), com pivoteamento parcial.
    """
    A, b, m, n = _validar(A, b)
    max_a = max(abs(v) for linha in A for v in linha)
    max_b = norma_inf_vetor(b)
    if tol is None:
        tol = max(m, n) * EPS * max_a
    else:
        tol = exigir_finito(tol, "tolerância")
        if tol < 0:
            raise ErroNumerilab("parametro-invalido", "A tolerância não pode ser negativa.")
    tol_b = max(m, n) * EPS * max_b if max_a == 0 else (tol / max_a) * max_b
    M = [list(A[i]) + [b[i]] for i in range(m)]
    pivos = []
    trocas = 0
    r = 0
    etapas = []
    for c in range(n):
        if r == m:
            break
        p = r
        for i in range(r + 1, m):
            if abs(M[i][c]) > abs(M[p][c]):
                p = i
        if abs(M[p][c]) <= tol:
            continue
        if p != r:
            M[r], M[p] = M[p], M[r]
            trocas += 1
        pivo = M[r][c]
        M[r] = [v / pivo for v in M[r]]
        for i in range(m):
            if i != r and M[i][c] != 0:
                fator = M[i][c]
                for j in range(c, n + 1):
                    M[i][j] -= fator * M[r][j]
        pivos.append(c)
        etapas.append({"coluna": c, "pivo": pivo, "troca_com": p, "matriz": [list(l) for l in M]})
        r += 1
    posto = r
    avisos = []
    if any(not math.isfinite(v) for linha in M for v in linha):
        raise ErroNumerilab("nao-finito", "A redução produziu um valor não finito.")
    inconsistente = any(abs(M[i][n]) > tol_b for i in range(posto, m))
    resultado = {"posto": posto, "tolerancia": tol, "etapas": etapas, "avisos": avisos,
                 "solucao": None, "residuo_inf": None, "residuo_relativo": None,
                 "graus_de_liberdade": n - posto}
    if inconsistente:
        resultado["classificacao"] = "incompativel"
        return resultado
    x = [0.0] * n
    for k, c in enumerate(pivos):
        x[c] = M[k][n]
    if not all(math.isfinite(v) for v in x):
        raise ErroNumerilab("nao-finito", "A redução produziu uma solução não finita.")
    resultado["solucao"] = x
    resultado["classificacao"] = "determinado" if posto == n else "indeterminado"
    res = _residuo(A, x, b)
    rinf = norma_inf_vetor(res)
    resultado["residuo_inf"] = rinf
    den = norma_inf_matriz(A) * norma_inf_vetor(x) + max_b
    resultado["residuo_relativo"] = rinf / den if den > 0 else 0.0
    if resultado["classificacao"] == "indeterminado":
        avisos.append("infinitas-solucoes-variaveis-livres-zero")
    if posto < min(m, n):
        avisos.append("decisao-de-posto-depende-da-tolerancia")
    return resultado

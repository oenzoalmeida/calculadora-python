"""Validação cruzada ao vivo contra bibliotecas independentes: NumPy, SciPy e mpmath.

As bibliotecas são dependências SÓ de teste (requirements-dev.txt); o núcleo não
as usa. No CI defina NUMERILAB_EXIGIR_REFERENCIAS=1: sem elas os testes falham em
vez de serem pulados em silêncio.
"""

import math
import os
import random
import unittest

EXIGIR = os.environ.get("NUMERILAB_EXIGIR_REFERENCIAS") == "1"

try:
    import mpmath as mp
    import numpy as np
    import scipy.integrate as sci
    import scipy.interpolate as sip
    import scipy.optimize as sop
    TEM_REFERENCIAS = True
except ImportError:  # pragma: no cover
    TEM_REFERENCIAS = False

from numerilab import (
    bissecao, criar_funcao, gauss_seidel, lagrange, newton, newton_diferencas_divididas,
    nos_chebyshev, resolver_gauss, secante, simpson, trapezios,
)


@unittest.skipUnless(TEM_REFERENCIAS or EXIGIR, "NumPy, SciPy e mpmath não instalados")
class ValidacaoCruzadaTests(unittest.TestCase):
    def test_dependencias_presentes_quando_exigidas(self):
        if EXIGIR:
            self.assertTrue(TEM_REFERENCIAS, "NUMERILAB_EXIGIR_REFERENCIAS=1 mas faltam NumPy/SciPy/mpmath")

    def test_raizes_contra_scipy_brentq_e_mpmath(self):
        mp.mp.dps = 50
        casos = [("x^3-x-2", lambda x: x ** 3 - x - 2, 1, 2), ("cos(x)-x", lambda x: math.cos(x) - x, 0, 1),
                 ("exp(x)-3", lambda x: math.exp(x) - 3, 0, 2), ("ln(x)+x", lambda x: math.log(x) + x, 0.1, 1)]
        for expr, g, a, b in casos:
            with self.subTest(expr=expr):
                f = criar_funcao(expr)
                ref_scipy = sop.brentq(g, a, b, xtol=1e-14, rtol=1e-14)
                ref_mp = float(mp.findroot(lambda t: eval_mp(expr, t), (a + b) / 2, tol=1e-40))
                self.assertAlmostEqual(ref_scipy, ref_mp, places=12)  # as referências concordam entre si
                for r in (bissecao(f, a, b, 1e-13), secante(f, a, b, 1e-13)):
                    self.assertLess(abs(r["raiz"] - ref_mp), 1e-10)
                self.assertLess(abs(newton(f, (a + b) / 2, tol=1e-13)["raiz"] - ref_mp), 1e-9)

    def test_integracao_contra_scipy_quad_e_mpmath(self):
        mp.mp.dps = 40
        casos = [("sin(x)", math.sin, 0, math.pi, lambda x: mp.sin(x)), ("exp(-x^2)", lambda x: math.exp(-x * x), 0, 2,
                                                                       lambda x: mp.exp(-x * x)),
                 ("1/(1+x^2)", lambda x: 1 / (1 + x * x), 0, 1, lambda x: 1 / (1 + x * x))]
        for expr, g, a, b, gm in casos:
            with self.subTest(expr=expr):
                f = criar_funcao(expr)
                ref_sc = sci.quad(g, a, b, epsabs=1e-14, epsrel=1e-14)[0]
                ref_mp = float(mp.quad(gm, [a, b]))
                self.assertAlmostEqual(ref_sc, ref_mp, places=12)
                r = simpson(f, a, b, 400)
                self.assertLess(abs(r["valor"] - ref_mp), 1e-10)
                # o erro estimado não pode subestimar o erro real por mais de uma ordem de grandeza
                real = abs(r["valor"] - ref_mp)
                self.assertLess(real, 10 * max(r["erro_estimado"], 1e-15))
                self.assertLess(abs(trapezios(f, a, b, 4000)["valor"] - ref_mp), 1e-6)

    def test_interpolacao_contra_scipy_e_mpmath(self):
        mp.mp.dps = 60
        xs = list(nos_chebyshev(-1, 1, 12))
        f = lambda x: 1 / (1 + 25 * x * x)  # noqa: E731
        ys = [f(x) for x in xs]
        baric = sip.BarycentricInterpolator(xs, ys)
        for x in (-0.9, -0.33, 0.0, 0.41, 0.97):
            with self.subTest(x=x):
                ref_mp = float(mp_lagrange(xs, ys, x))
                self.assertAlmostEqual(float(baric(x)), ref_mp, places=12)
                self.assertLess(abs(lagrange(xs, ys, x)["valor"] - ref_mp), 1e-12)
                self.assertLess(abs(newton_diferencas_divididas(xs, ys, x)["valor"] - ref_mp), 1e-12)

    def test_sistemas_contra_numpy_e_mpmath(self):
        rnd = random.Random(7)
        for n in (3, 5, 8, 12):
            with self.subTest(n=n):
                A = [[rnd.uniform(-1, 1) for _ in range(n)] for _ in range(n)]
                for i in range(n):
                    A[i][i] += n * 0.8
                b = [rnd.uniform(-2, 2) for _ in range(n)]
                x_np = np.linalg.solve(np.array(A), np.array(b))
                x_mp = [float(v) for v in mp.lu_solve(mp.matrix(A), mp.matrix(b))]
                r = resolver_gauss(A, b)
                self.assertLess(max(abs(a - c) for a, c in zip(r["solucao"], x_mp)), 1e-13)
                self.assertLess(max(abs(a - c) for a, c in zip(x_np, x_mp)), 1e-13)
                cond_np = np.linalg.cond(np.array(A), np.inf)
                self.assertAlmostEqual(r["condicao_inf"] / cond_np, 1.0, places=8)
                self.assertAlmostEqual(r["determinante"] / np.linalg.det(np.array(A)), 1.0, places=8)

    def test_classificacao_contra_posto_do_numpy(self):
        rnd = random.Random(11)
        for _ in range(40):
            m, n = rnd.randint(2, 5), rnd.randint(2, 5)
            k = rnd.randint(1, min(m, n))
            U = [[rnd.randint(-3, 3) for _ in range(k)] for _ in range(m)]
            V = [[rnd.randint(-3, 3) for _ in range(n)] for _ in range(k)]
            A = [[sum(U[i][t] * V[t][j] for t in range(k)) for j in range(n)] for i in range(m)]
            b = [rnd.randint(-5, 5) for _ in range(m)]
            posto_a = np.linalg.matrix_rank(np.array(A, dtype=float))
            posto_ab = np.linalg.matrix_rank(np.array([A[i] + [b[i]] for i in range(m)], dtype=float))
            esperado = "incompativel" if posto_a != posto_ab else ("determinado" if posto_a == n else "indeterminado")
            r = resolver_gauss([[float(x) for x in l] for l in A], [float(x) for x in b])
            with self.subTest(A=A, b=b):
                self.assertEqual(r["classificacao"], esperado)
                self.assertEqual(r["posto"], posto_a)

    def test_gauss_seidel_contra_numpy(self):
        A = [[10, -1, 2, 0], [-1, 11, -1, 3], [2, -1, 10, -1], [0, 3, -1, 8]]
        b = [6, 25, -11, 15]
        r = gauss_seidel(A, b, tol=1e-13)
        self.assertLess(max(abs(a - c) for a, c in zip(r["solucao"], np.linalg.solve(np.array(A, float), np.array(b, float)))), 1e-10)

    def test_funcoes_elementares_contra_mpmath_em_ulps(self):
        from numerilab import avaliar_expressao, distancia_ulp
        mp.mp.dps = 50
        rnd = random.Random(3)
        for nome, fm in [("sin", mp.sin), ("cos", mp.cos), ("atan", mp.atan), ("exp", mp.exp), ("tanh", mp.tanh),
                         ("sinh", mp.sinh), ("cosh", mp.cosh)]:
            for _ in range(60):
                x = rnd.uniform(-5, 5)
                got = avaliar_expressao(nome + "(x)", {"x": x})["valor"]
                self.assertLessEqual(distancia_ulp(got, float(fm(x))), 2, (nome, x))


def eval_mp(expr, t):
    return {"x^3-x-2": lambda: t ** 3 - t - 2, "cos(x)-x": lambda: mp.cos(t) - t,
            "exp(x)-3": lambda: mp.exp(t) - 3, "ln(x)+x": lambda: mp.log(t) + t}[expr]()


def mp_lagrange(xs, ys, x):
    xs = [mp.mpf(v) for v in xs]
    ys = [mp.mpf(v) for v in ys]
    x = mp.mpf(x)
    total = mp.mpf(0)
    for i in range(len(xs)):
        t = ys[i]
        for j in range(len(xs)):
            if j != i:
                t = t * (x - xs[j]) / (xs[i] - xs[j])
        total += t
    return total


if __name__ == "__main__":
    unittest.main()

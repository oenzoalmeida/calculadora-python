"""Analisador léxico e sintático próprio para expressões matemáticas.

Estratégia: descida recursiva com uma função por nível de precedência. Nada de
eval, exec, compile ou equivalentes: o texto vira tokens, os tokens viram uma
árvore (AST) e a árvore é avaliada por um interpretador próprio.

Gramática (EBNF; ver web/docs/GRAMATICA.md):

    expressao := soma
    soma      := produto { ("+" | "-") produto }          (esquerda)
    produto   := unario  { ("*" | "/") unario }           (esquerda)
    unario    := ("+" | "-") unario | potencia
    potencia  := primario [ "^" unario ]                  (direita)
    primario  := NUMERO | IDENT | IDENT "(" args ")" | "(" soma ")"
    args      := soma { ("," | ";") soma }

Consequências da gramática (a semântica é a mesma em Python e JavaScript):
- -2^2   = -(2^2) = -4   (o unário tem precedência menor que ^);
- 2^3^2  = 2^(3^2) = 512 (^ associa à direita);
- 2^-1   = 0.5           (o expoente é um `unario`);
- 8/2/2  = (8/2)/2 = 2   (/ associa à esquerda);
- não existe multiplicação implícita: "2x" e "2(3)" são erros de sintaxe.

Decimais: apenas ponto ("1.5"). A vírgula separa argumentos de função; fora de
uma chamada ela é recusada com o código `virgula-decimal`.
"""

import math

from .errors import ErroNumerilab
from .formatacao import formatar_numero

MAX_EXPRESSAO = 500   # caracteres
MAX_PROFUNDIDADE = 64  # aninhamento de parênteses, unários e potências
MAX_NOS = 256         # nós da árvore: custo de avaliação O(nós) por ponto

CONSTANTES = {"pi": math.pi, "e": math.e, "tau": 2 * math.pi}
MENOR_NORMAL = 2.2250738585072014e-308

_SUBSTITUICOES = {"\u2212": "-", "\u00d7": "*", "\u00f7": "/"}  # − × ÷ da calculadora


# --------------------------------------------------------------------------
# Análise léxica
# --------------------------------------------------------------------------

def _erro(codigo, mensagem, posicao=None):
    return ErroNumerilab(codigo, mensagem, {"posicao": posicao} if posicao is not None else None)


def tokenizar(texto):
    """Devolve a lista de tokens (tipo, valor, posicao). Último token: ('fim', None, n)."""
    if not isinstance(texto, str) or texto.strip() == "":
        raise _erro("expressao-vazia", "A expressão está vazia.")
    if len(texto) > MAX_EXPRESSAO:
        raise _erro("expressao-longa", "A expressão passa de %d caracteres." % MAX_EXPRESSAO)
    tokens = []
    i, n = 0, len(texto)
    while i < n:
        c = _SUBSTITUICOES.get(texto[i], texto[i])
        if c in " \t\r\n":
            i += 1
        elif c in "+-*/^":
            tokens.append(("op", c, i))
            i += 1
        elif c == "(":
            tokens.append(("(", c, i))
            i += 1
        elif c == ")":
            tokens.append((")", c, i))
            i += 1
        elif c in ",;":
            tokens.append((",", c, i))
            i += 1
        elif ("0" <= c <= "9") or c == ".":
            j = i
            digitos = 0
            while j < n and "0" <= texto[j] <= "9":
                j += 1
                digitos += 1
            if j < n and texto[j] == ".":
                j += 1
                while j < n and "0" <= texto[j] <= "9":
                    j += 1
                    digitos += 1
            if digitos == 0 or (j < n and texto[j] == "."):
                raise _erro("numero-malformado", "Número mal formado perto da posição %d." % (i + 1), i)
            mantissa_fim = j
            if j < n and texto[j] in "eE":
                k = j + 1
                if k < n and texto[k] in "+-":
                    k += 1
                inicio_exp = k
                while k < n and "0" <= texto[k] <= "9":
                    k += 1
                if k > inicio_exp:  # só consome o expoente se houver dígitos
                    j = k
            literal = texto[i:j]
            valor = float(literal)
            if math.isinf(valor):
                raise _erro("overflow", "O número %s não cabe em ponto flutuante de 64 bits." % literal, i)
            if valor == 0 and any(ch in "123456789" for ch in texto[i:mantissa_fim]):
                raise _erro("underflow", "O número %s é menor que o menor valor representável." % literal, i)
            tokens.append(("num", valor, i))
            i = j
        elif ("a" <= c <= "z") or ("A" <= c <= "Z") or c == "_":
            j = i + 1
            while j < n and (("a" <= texto[j] <= "z") or ("A" <= texto[j] <= "Z")
                             or ("0" <= texto[j] <= "9") or texto[j] == "_"):
                j += 1
            tokens.append(("id", texto[i:j], i))
            i = j
        else:
            raise _erro("caractere-invalido", "Caractere inválido '%s' na posição %d." % (texto[i], i + 1), i)
    tokens.append(("fim", None, n))
    return tokens


# --------------------------------------------------------------------------
# Funções disponíveis: nome -> aridade (None = dois ou mais)
# --------------------------------------------------------------------------

ARIDADE = {
    "sin": 1, "cos": 1, "tan": 1, "asin": 1, "acos": 1, "atan": 1,
    "sinh": 1, "cosh": 1, "tanh": 1, "exp": 1, "ln": 1, "log10": 1, "log2": 1,
    "sqrt": 1, "abs": 1, "floor": 1, "ceil": 1, "sign": 1, "rad": 1, "deg": 1,
    "atan2": 2, "min": None, "max": None,
}


# --------------------------------------------------------------------------
# Análise sintática
# --------------------------------------------------------------------------

class _Parser:
    def __init__(self, tokens, variaveis):
        self.t = tokens
        self.i = 0
        self.variaveis = tuple(variaveis)
        self.nos = 0
        self.prof = 0

    def _olhar(self):
        return self.t[self.i]

    def _consumir(self):
        tok = self.t[self.i]
        self.i += 1
        return tok

    def _no(self, no):
        self.nos += 1
        if self.nos > MAX_NOS:
            raise _erro("complexidade-excessiva", "A expressão tem mais de %d elementos." % MAX_NOS)
        return no

    def _entrar(self):
        self.prof += 1
        if self.prof > MAX_PROFUNDIDADE:
            raise _erro("aninhamento-excessivo", "Aninhamento maior que %d níveis." % MAX_PROFUNDIDADE)

    def _sair(self):
        self.prof -= 1

    def analisar(self):
        no = self._soma()
        tipo, valor, pos = self._olhar()
        if tipo == "fim":
            return no
        if tipo == ")":
            raise _erro("parentese-inesperado", "Parêntese ')' sem abertura na posição %d." % (pos + 1), pos)
        if tipo == ",":
            raise _erro("virgula-decimal",
                        "Vírgula fora de uma chamada de função (posição %d). Use ponto como separador decimal." % (pos + 1), pos)
        raise _erro("token-inesperado", "Elemento inesperado na posição %d." % (pos + 1), pos)

    def _soma(self):
        no = self._produto()
        while self._olhar()[0] == "op" and self._olhar()[1] in "+-":
            op = self._consumir()[1]
            no = self._no(("bin", op, no, self._produto()))
        return no

    def _produto(self):
        no = self._unario()
        while self._olhar()[0] == "op" and self._olhar()[1] in "*/":
            op = self._consumir()[1]
            no = self._no(("bin", op, no, self._unario()))
        return no

    def _unario(self):
        tipo, valor, _ = self._olhar()
        if tipo == "op" and valor in "+-":
            self._consumir()
            self._entrar()
            operando = self._unario()
            self._sair()
            return operando if valor == "+" else self._no(("neg", operando))
        return self._potencia()

    def _potencia(self):
        base = self._primario()
        if self._olhar()[0] == "op" and self._olhar()[1] == "^":
            self._consumir()
            self._entrar()
            expoente = self._unario()
            self._sair()
            return self._no(("bin", "^", base, expoente))
        return base

    def _primario(self):
        tipo, valor, pos = self._consumir()
        if tipo == "num":
            return self._no(("num", valor))
        if tipo == "id":
            if self._olhar()[0] == "(":
                return self._chamada(valor, pos)
            if valor in CONSTANTES:
                return self._no(("num", CONSTANTES[valor]))
            if valor in self.variaveis:
                return self._no(("var", valor))
            if valor in ARIDADE:
                raise _erro("variavel-desconhecida",
                            "'%s' é uma função e precisa de parênteses, como %s(...)." % (valor, valor), pos)
            raise _erro("variavel-desconhecida", "Símbolo desconhecido '%s'." % valor, pos)
        if tipo == "(":
            self._entrar()
            no = self._soma()
            tp, _, pp = self._olhar()
            if tp == "fim":
                raise _erro("parentese-nao-fechado", "Falta fechar o parêntese aberto na posição %d." % (pos + 1), pos)
            if tp == ",":
                raise _erro("virgula-decimal",
                            "Vírgula fora de uma chamada de função (posição %d). Use ponto como separador decimal." % (pp + 1), pp)
            if tp != ")":
                raise _erro("token-inesperado", "Elemento inesperado na posição %d." % (pp + 1), pp)
            self._consumir()
            self._sair()
            return no
        if tipo == "fim":
            raise _erro("fim-inesperado", "A expressão termina antes de estar completa.", pos)
        raise _erro("token-inesperado", "Elemento inesperado na posição %d." % (pos + 1), pos)

    def _chamada(self, nome, pos):
        if nome not in ARIDADE:
            raise _erro("funcao-desconhecida", "Função desconhecida '%s'." % nome, pos)
        self._consumir()  # '('
        self._entrar()
        args = []
        if self._olhar()[0] == ")":
            self._consumir()
        else:
            args.append(self._soma())
            while self._olhar()[0] == ",":
                self._consumir()
                args.append(self._soma())
            tp, _, pp = self._olhar()
            if tp == "fim":
                raise _erro("parentese-nao-fechado", "Falta fechar o parêntese da chamada de '%s'." % nome, pos)
            if tp != ")":
                raise _erro("token-inesperado", "Elemento inesperado na posição %d." % (pp + 1), pp)
            self._consumir()
        self._sair()
        esperado = ARIDADE[nome]
        if (esperado is None and len(args) < 2) or (esperado is not None and len(args) != esperado):
            quant = "pelo menos 2" if esperado is None else str(esperado)
            raise _erro("aridade-invalida", "'%s' espera %s argumento(s) e recebeu %d." % (nome, quant, len(args)), pos)
        return self._no(("call", nome, tuple(args)))


def compilar(texto, variaveis=("x",)):
    """Converte o texto em AST (tuplas imutáveis). Lança ErroNumerilab de sintaxe."""
    return _Parser(tokenizar(texto), variaveis).analisar()


# --------------------------------------------------------------------------
# Avaliação
# --------------------------------------------------------------------------

def _registrar(avisos, codigo):
    if avisos is not None and codigo not in avisos:
        avisos.append(codigo)


def _checar(r, avisos=None, verificar_underflow=False, entradas_nao_nulas=False):
    if math.isnan(r):
        raise ErroNumerilab("dominio-invalido", "A operação não tem resultado real.")
    if math.isinf(r):
        raise ErroNumerilab("overflow", "O resultado excede o maior valor representável (overflow).")
    if verificar_underflow and entradas_nao_nulas:
        if r == 0:
            _registrar(avisos, "underflow-zero")
        elif abs(r) < MENOR_NORMAL:
            _registrar(avisos, "underflow-subnormal")
    return r


def _potencia(a, b, avisos):
    if a == 0 and b < 0:
        raise ErroNumerilab("divisao-por-zero", "Zero elevado a expoente negativo é divisão por zero.")
    if a < 0 and b != math.floor(b):
        raise ErroNumerilab("dominio-invalido", "Base negativa com expoente fracionário não tem resultado real.")
    try:
        r = math.pow(a, b)
    except OverflowError:
        raise ErroNumerilab("overflow", "O resultado excede o maior valor representável (overflow).")
    except ValueError:
        raise ErroNumerilab("dominio-invalido", "A operação não tem resultado real.")
    return _checar(r, avisos, True, a != 0)


def _funcao(nome, v, avisos):
    try:
        if nome == "sin": r = math.sin(v[0])
        elif nome == "cos": r = math.cos(v[0])
        elif nome == "tan": r = math.tan(v[0])
        elif nome == "atan": r = math.atan(v[0])
        elif nome == "sinh": r = math.sinh(v[0])
        elif nome == "cosh": r = math.cosh(v[0])
        elif nome == "tanh": r = math.tanh(v[0])
        elif nome == "exp":
            r = math.exp(v[0])
            return _checar(r, avisos, True, True)
        elif nome in ("asin", "acos"):
            if abs(v[0]) > 1:
                raise ErroNumerilab("dominio-invalido", "%s só aceita valores entre -1 e 1." % nome)
            r = math.asin(v[0]) if nome == "asin" else math.acos(v[0])
        elif nome in ("ln", "log10", "log2"):
            if v[0] <= 0:
                raise ErroNumerilab("dominio-invalido", "%s só aceita valores positivos." % nome)
            r = {"ln": math.log, "log10": math.log10, "log2": math.log2}[nome](v[0])
        elif nome == "sqrt":
            if v[0] < 0:
                raise ErroNumerilab("dominio-invalido", "sqrt não aceita valores negativos.")
            r = math.sqrt(v[0])
        elif nome == "abs": r = abs(v[0])
        elif nome == "floor": r = float(math.floor(v[0]))
        elif nome == "ceil": r = float(math.ceil(v[0]))
        elif nome == "sign": r = 0.0 if v[0] == 0 else (1.0 if v[0] > 0 else -1.0)
        elif nome == "rad": r = v[0] * math.pi / 180
        elif nome == "deg": r = v[0] * 180 / math.pi
        elif nome == "atan2": r = math.atan2(v[0], v[1])
        elif nome == "min": r = min(v)
        elif nome == "max": r = max(v)
        else:
            raise ErroNumerilab("funcao-desconhecida", "Função desconhecida '%s'." % nome)
    except OverflowError:
        raise ErroNumerilab("overflow", "O resultado excede o maior valor representável (overflow).")
    except ValueError:
        raise ErroNumerilab("dominio-invalido", "A operação não tem resultado real.")
    return _checar(r, avisos)


def avaliar(no, variaveis=None, avisos=None):
    """Avalia a AST. `variaveis` mapeia nome -> float. `avisos` (lista) recebe
    códigos de underflow. Erros: ErroNumerilab (dominio, precisao)."""
    t = no[0]
    if t == "num":
        return no[1]
    if t == "var":
        return variaveis[no[1]]
    if t == "neg":
        return -avaliar(no[1], variaveis, avisos)
    if t == "bin":
        op = no[1]
        a = avaliar(no[2], variaveis, avisos)
        b = avaliar(no[3], variaveis, avisos)
        if op == "+":
            return _checar(a + b, avisos)
        if op == "-":
            return _checar(a - b, avisos)
        if op == "*":
            return _checar(a * b, avisos, True, a != 0 and b != 0)
        if op == "/":
            if b == 0:
                raise ErroNumerilab("divisao-por-zero", "Divisão por zero.")
            return _checar(a / b, avisos, True, a != 0)
        return _potencia(a, b, avisos)
    valores = [avaliar(arg, variaveis, avisos) for arg in no[2]]
    return _funcao(no[1], valores, avisos)


def avaliar_expressao(texto, variaveis=None):
    """Atalho: compila e avalia. Devolve {'valor': float, 'avisos': [...]}.

    `variaveis` é um dict (por exemplo {'x': 2.0}); só esses nomes são aceitos."""
    variaveis = {k: float(v) for k, v in (variaveis or {}).items()}
    ast = compilar(texto, tuple(variaveis))
    avisos = []
    valor = avaliar(ast, variaveis, avisos)
    return {"valor": valor, "avisos": avisos}


def criar_funcao(texto, variavel="x", avisos=None):
    """Devolve f(x) para uso nos métodos numéricos."""
    ast = compilar(texto, (variavel,))

    def f(x):
        return avaliar(ast, {variavel: float(x)}, avisos)

    f.expressao = texto
    return f


def para_texto(no):
    """Forma textual totalmente parentetizada (sem ambiguidade de precedência)."""
    t = no[0]
    if t == "num":
        return formatar_numero(no[1], 15, False)
    if t == "var":
        return no[1]
    if t == "neg":
        return "(-" + para_texto(no[1]) + ")"
    if t == "bin":
        return "(" + para_texto(no[2]) + " " + no[1] + " " + para_texto(no[3]) + ")"
    return no[1] + "(" + ", ".join(para_texto(a) for a in no[2]) + ")"


def etapas(no, variaveis=None):
    """Passos da avaliação em ordem pós-fixa: [{'texto': ..., 'valor': ...}] para
    cada nó que não é folha. Serve à interface e aos testes."""
    saida = []

    def visitar(n):
        valor = avaliar(n, variaveis)
        if n[0] not in ("num", "var"):
            for filho in (n[2:4] if n[0] == "bin" else (n[1:2] if n[0] == "neg" else n[2])):
                visitar(filho)
            saida.append({"texto": para_texto(n), "valor": valor})
        return valor

    visitar(no)
    return saida

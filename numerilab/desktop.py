"""Adaptador do núcleo numérico para formulários locais."""
import json
import math
from dataclasses import dataclass
from typing import Callable

from . import (
    ErroNumerilab, avaliar_expressao, bissecao, criar_funcao, derivada_numerica,
    falsa_posicao, formatar_numero, gauss_jordan, gauss_seidel, lagrange,
    newton, newton_diferencas_divididas, resolver_gauss, secante, simpson, trapezios,
)


@dataclass(frozen=True)
class Campo:
    nome: str
    inicial: str
    ler: Callable


@dataclass(frozen=True)
class Metodo:
    executar: Callable
    campos: tuple[Campo, ...]


def real(texto):
    numero = float(texto.replace(",", "."))
    if not math.isfinite(numero):
        raise ValueError("Informe um número finito.")
    return numero


def inteiro_limitado(texto, limite):
    n = int(texto)
    if not 1 <= n <= limite:
        raise ValueError(f"Informe um inteiro entre 1 e {limite}.")
    return n


def dados_json(texto, matriz=False):
    dados = json.loads(texto)
    limite = 20 if matriz else 50
    if not isinstance(dados, list) or not 1 <= len(dados) <= limite:
        raise ValueError(f"Use uma lista JSON com até {limite} elementos.")
    if matriz and any(not isinstance(linha, list) or not 1 <= len(linha) <= 20 for linha in dados):
        raise ValueError("Use linhas de até 20 números, agrupadas entre colchetes.")
    elementos = [v for linha in dados for v in linha] if matriz else dados
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in elementos):
        raise ValueError("A lista deve conter somente números finitos.")
    return dados


def texto_expressao(texto):
    if not texto:
        raise ValueError("Informe a expressão.")
    return texto


def campo_funcao(exemplo):
    return Campo("f(x)", exemplo, criar_funcao)


F_RAIZ = campo_funcao("x^2-2")
PV_RAIZ = (Campo("a", "1", real), Campo("b", "2", real))
N_QUAD = Campo("Subintervalos", "100", lambda s: inteiro_limitado(s, 2000))
DADOS_SISTEMA = (
    Campo("Matriz A (JSON)", "[[4,1],[1,3]]", lambda s: dados_json(s, matriz=True)),
    Campo("Vetor b (JSON)", "[1,2]", dados_json),
)
PONTOS = (
    Campo("Valores de x (JSON)", "[0,1,2]", dados_json),
    Campo("Valores de y (JSON)", "[0,1,4]", dados_json),
    Campo("x a interpolar", "1.5", real),
)
METODOS = {
    "Avaliar expressão": Metodo(avaliar_expressao, (Campo("Expressão", "sin(pi/2)+2^3", texto_expressao),)),
    "Bisseção": Metodo(bissecao, (F_RAIZ, *PV_RAIZ)),
    "Falsa posição": Metodo(falsa_posicao, (F_RAIZ, *PV_RAIZ)),
    "Newton-Raphson": Metodo(newton, (F_RAIZ, Campo("x inicial", "1.5", real))),
    "Secante": Metodo(secante, (F_RAIZ, Campo("x inicial", "1", real), Campo("Segundo x", "2", real))),
    "Derivação": Metodo(derivada_numerica, (campo_funcao("x^2"), Campo("x", "2", real))),
    "Trapézios": Metodo(trapezios, (campo_funcao("x^2"), Campo("a", "0", real), Campo("b", "1", real), N_QUAD)),
    "Simpson": Metodo(simpson, (campo_funcao("x^2"), Campo("a", "0", real), Campo("b", "1", real), N_QUAD)),
    "Lagrange": Metodo(lagrange, PONTOS),
    "Newton (interpolação)": Metodo(newton_diferencas_divididas, PONTOS),
    "Eliminação de Gauss": Metodo(resolver_gauss, DADOS_SISTEMA),
    "Gauss-Jordan": Metodo(gauss_jordan, DADOS_SISTEMA),
    "Gauss-Seidel": Metodo(gauss_seidel, DADOS_SISTEMA),
}


def executar_metodo(nome, campos):
    metodo = METODOS[nome]
    if len(campos) != len(metodo.campos):
        raise ValueError("Confira os campos do método selecionado.")
    argumentos = []
    for campo, texto in zip(metodo.campos, campos):
        try:
            if len(texto) > 4_000:
                raise ValueError("A entrada é longa demais.")
            argumentos.append(campo.ler(texto.strip()))
        except (ValueError, OverflowError, RecursionError, ErroNumerilab) as erro:
            mensagem = str(erro) if isinstance(erro, ErroNumerilab) else (
                "Use o formato indicado no exemplo."
                if type(erro) in (json.JSONDecodeError, OverflowError, RecursionError)
                or str(erro).startswith(("could not convert", "invalid literal"))
                else str(erro)
            )
            raise ValueError(f"{campo.nome}: {mensagem}") from erro
    return metodo.executar(*argumentos)


MOTIVOS = {
    "max-iter": "Limite de iterações atingido",
    "estagnacao-precisao": "A precisão numérica não permite avançar",
    "ciclo-detectado": "As aproximações entraram em ciclo",
    "residuo-zero": "Resíduo zero na precisão utilizada",
    "residuo-zero-no-extremo": "Resíduo zero em um extremo do intervalo",
    "tolerancia-residuo": "Resíduo dentro da tolerância",
    "tolerancia-intervalo": "Intervalo dentro da tolerância",
    "tolerancia-passo": "Variação entre iterações dentro da tolerância",
}
AVISOS = {
    "possivel-descontinuidade": "A função pode ser descontínua no intervalo.",
    "residuo-zero-nao-e-convergencia": "Resíduo zero não garante uma aproximação confiável.",
    "passo-pequeno-residuo-grande": "O passo ficou pequeno, mas o resíduo ainda é alto.",
    "mal-condicionada": "Pequenas variações nos dados podem mudar bastante a solução.",
    "singular-numericamente": "O sistema está próximo de ser singular.",
    "sem-dominancia-diagonal-convergencia-nao-garantida": "A convergência não é garantida sem dominância diagonal.",
    "infinitas-solucoes-variaveis-livres-zero": "Exemplo de solução com variáveis livres iguais a zero.",
    "limite-de-iteracoes": "Limite de iterações atingido.",
    "cancelamento-numerico": "A subtração de valores próximos pode perder precisão.",
    "grau-alto": "O grau alto pode deixar a interpolação instável.",
    "nos-quase-repetidos": "Pontos muito próximos podem reduzir a precisão.",
    "extrapolacao": "O ponto está fora do intervalo dos dados; a estimativa pode ser ruim.",
    "erro-de-truncamento-alto": "A estimativa de erro de truncamento é alta.",
    "underflow-zero": "Um valor muito pequeno foi arredondado para zero.",
    "underflow-subnormal": "Um valor muito pequeno perdeu precisão.",
}


def resumo(resultado):
    linhas = []
    if "convergiu" in resultado:
        linhas.append("Convergiu." if resultado["convergiu"] else "Não convergiu. Valor exibido apenas para diagnóstico.")
        if resultado.get("motivo") in MOTIVOS:
            linhas.append("Parada: " + MOTIVOS[resultado["motivo"]] + ".")
    if "classificacao" in resultado:
        classe = {
            "determinado": "Solução única", "indeterminado": "Infinitas soluções",
            "inconsistente": "Sistema sem solução", "incompativel": "Sistema sem solução",
        }.get(resultado["classificacao"], "Consulte os diagnósticos do sistema.")
        linhas.append(classe + ".")
    for chave, rotulo in (
        ("valor", "Valor"), ("raiz", "Raiz aproximada"), ("solucao", "Solução"),
        ("erro_estimado", "Erro estimado"), ("residuo", "Resíduo"),
        ("residuo_inf", "Norma do resíduo"), ("n_iteracoes", "Iterações"),
    ):
        valor = resultado.get(chave)
        if valor is None:
            continue
        mostrado = (
            "[" + "; ".join(formatar_numero(v) for v in valor) + "]" if isinstance(valor, list)
            else str(valor) if chave == "n_iteracoes" else formatar_numero(valor)
        )
        linhas.append(f"{rotulo}: {mostrado}")
    if "erro_estimado" in resultado and resultado["erro_estimado"] is None:
        linhas.append("Erro estimado: indisponível.")
    desconhecido = False
    for aviso in dict.fromkeys(resultado.get("avisos", ())):
        if aviso in AVISOS:
            linhas.append("Atenção: " + AVISOS[aviso])
        else:
            desconhecido = True
    if desconhecido:
        linhas.append("Atenção: o núcleo registrou ressalvas numéricas. Confira a adequação do método.")
    return "\n".join(linhas)


def montar_painel(janela):
    import tkinter as tk
    from tkinter import ttk

    janela.title("NumeriLab | Métodos numéricos")
    janela.minsize(510, 440)
    moldura = ttk.Frame(janela, padding=16)
    moldura.pack(fill="both", expand=True)
    ttk.Label(moldura, text="Método").pack(anchor="w")
    selecionado = tk.StringVar(janela, next(iter(METODOS)))
    seletor = ttk.Combobox(moldura, textvariable=selecionado, values=tuple(METODOS), state="readonly")
    seletor.pack(fill="x", pady=(2, 10))
    ttk.Label(moldura, text="Nos vetores, matrizes e funções, use ponto nos decimais.",
              wraplength=465).pack(anchor="w", pady=(0, 8))
    formulario = ttk.Frame(moldura)
    formulario.columnconfigure(1, weight=1)
    formulario.pack(fill="x")
    saida = tk.Text(moldura, height=10, wrap="word", state="disabled",
                    takefocus=True, name="resultado")
    barra = ttk.Scrollbar(moldura, orient="vertical", command=saida.yview)
    saida.configure(yscrollcommand=barra.set)
    entradas = []

    def escrever(mensagem):
        saida.configure(state="normal")
        saida.delete("1.0", "end")
        saida.insert("1.0", mensagem)
        saida.configure(state="disabled")

    def calcular(_evento=None):
        try:
            resultado = executar_metodo(selecionado.get(), [entrada.get() for entrada in entradas])
            escrever(resumo(resultado))
        except (ValueError, ErroNumerilab, OverflowError) as erro:
            escrever("Não foi possível calcular: " + str(erro))

    def trocar_campos(_evento=None):
        for widget in formulario.winfo_children():
            widget.destroy()
        entradas.clear()
        for i, campo in enumerate(METODOS[selecionado.get()].campos):
            ttk.Label(formulario, text=campo.nome).grid(row=i, column=0, sticky="w", padx=(0, 10), pady=4)
            texto = tk.StringVar(janela, campo.inicial)
            entrada = ttk.Entry(formulario, textvariable=texto)
            entrada.grid(row=i, column=1, sticky="ew", pady=4)
            entrada.bind("<Return>", calcular)
            texto.trace_add("write", lambda *_: escrever("Entradas alteradas. Calcule de novo."))
            entrada.valor = texto
            entradas.append(entrada)
        escrever("Edite os campos ou calcule com o exemplo preenchido.")

    ttk.Button(moldura, text="Calcular", command=calcular, name="calcular").pack(anchor="w", pady=10)
    barra.pack(side="right", fill="y")
    saida.pack(side="left", fill="both", expand=True)
    seletor.bind("<<ComboboxSelected>>", trocar_campos)
    trocar_campos()
    seletor.focus_set()
    return moldura


def abrir_painel(janela_pai):
    import tkinter as tk

    janela = tk.Toplevel(janela_pai)
    montar_painel(janela)
    return janela


def iniciar():
    import tkinter as tk

    janela = tk.Tk()
    montar_painel(janela)
    janela.mainloop()

"""Erros do NumeriLab.

Todo erro carrega um `codigo` estável (igual nas versões Python e JavaScript,
verificado pelas tabelas compartilhadas) e uma `categoria`:

- sintaxe: a entrada não pertence à gramática ou excede um limite de tamanho;
- dominio: a operação não está definida para esses valores (divisão por zero,
  raiz de negativo, logaritmo de não positivo);
- precisao: o resultado não cabe em ponto flutuante (overflow, não finito);
- aplicabilidade: o método não se aplica (sem mudança de sinal, derivada nula,
  matriz singular, pontos repetidos);
- convergencia: o método divergiu;
- parametro: argumento fora do permitido (intervalo inválido, tolerância, limites).
"""

CATEGORIAS = {
    # sintaxe
    "expressao-vazia": "sintaxe",
    "expressao-longa": "sintaxe",
    "caractere-invalido": "sintaxe",
    "numero-malformado": "sintaxe",
    "token-inesperado": "sintaxe",
    "fim-inesperado": "sintaxe",
    "parentese-nao-fechado": "sintaxe",
    "parentese-inesperado": "sintaxe",
    "virgula-decimal": "sintaxe",
    "funcao-desconhecida": "sintaxe",
    "variavel-desconhecida": "sintaxe",
    "aridade-invalida": "sintaxe",
    "aninhamento-excessivo": "sintaxe",
    "complexidade-excessiva": "sintaxe",
    # dominio
    "divisao-por-zero": "dominio",
    "dominio-invalido": "dominio",
    # precisao
    "overflow": "precisao",
    "nao-finito": "precisao",
    "underflow": "precisao",
    # aplicabilidade
    "sem-mudanca-de-sinal": "aplicabilidade",
    "derivada-nula": "aplicabilidade",
    "secante-horizontal": "aplicabilidade",
    "pontos-repetidos": "aplicabilidade",
    "diagonal-nula": "aplicabilidade",
    "singular": "aplicabilidade",
    "sistema-nao-quadrado": "aplicabilidade",
    # convergencia
    "divergencia": "convergencia",
    # parametro
    "intervalo-invalido": "parametro",
    "parametro-invalido": "parametro",
    "dimensao-invalida": "parametro",
    "limite-excedido": "parametro",
    "passo-nao-representavel": "parametro",
}


class ErroNumerilab(Exception):
    """Erro com código estável, categoria e mensagem em português."""

    def __init__(self, codigo, mensagem, detalhes=None):
        super().__init__(mensagem)
        if codigo not in CATEGORIAS:
            raise ValueError("código de erro desconhecido: " + codigo)
        self.codigo = codigo
        self.categoria = CATEGORIAS[codigo]
        self.mensagem = mensagem
        self.detalhes = detalhes or {}

    def __str__(self):
        return self.mensagem

    def como_dict(self):
        return {"codigo": self.codigo, "categoria": self.categoria, "mensagem": self.mensagem}

/**
 * Erros do NumeriLab. Mesmos códigos e categorias de numerilab/errors.py
 * (a igualdade é verificada em tests/numerilab.test.mjs contra uma tabela gerada pelo Python).
 */
export const CATEGORIAS = {
  'expressao-vazia': 'sintaxe', 'expressao-longa': 'sintaxe', 'caractere-invalido': 'sintaxe',
  'numero-malformado': 'sintaxe', 'token-inesperado': 'sintaxe', 'fim-inesperado': 'sintaxe',
  'parentese-nao-fechado': 'sintaxe', 'parentese-inesperado': 'sintaxe', 'virgula-decimal': 'sintaxe',
  'funcao-desconhecida': 'sintaxe', 'variavel-desconhecida': 'sintaxe', 'aridade-invalida': 'sintaxe',
  'aninhamento-excessivo': 'sintaxe', 'complexidade-excessiva': 'sintaxe',
  'divisao-por-zero': 'dominio', 'dominio-invalido': 'dominio',
  'overflow': 'precisao', 'nao-finito': 'precisao', 'underflow': 'precisao',
  'sem-mudanca-de-sinal': 'aplicabilidade', 'derivada-nula': 'aplicabilidade',
  'secante-horizontal': 'aplicabilidade', 'pontos-repetidos': 'aplicabilidade',
  'diagonal-nula': 'aplicabilidade', 'singular': 'aplicabilidade', 'sistema-nao-quadrado': 'aplicabilidade',
  'divergencia': 'convergencia',
  'intervalo-invalido': 'parametro', 'parametro-invalido': 'parametro',
  'dimensao-invalida': 'parametro', 'limite-excedido': 'parametro',
  'passo-nao-representavel': 'parametro',
};

export class ErroNumerilab extends Error {
  constructor(codigo, mensagem, detalhes = {}) {
    super(mensagem);
    if (!(codigo in CATEGORIAS)) throw new Error('código de erro desconhecido: ' + codigo);
    this.name = 'ErroNumerilab';
    this.codigo = codigo;
    this.categoria = CATEGORIAS[codigo];
    this.mensagem = mensagem;
    this.detalhes = detalhes;
  }
}

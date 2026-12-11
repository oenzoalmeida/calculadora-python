/** Textos da interface: nenhum identificador interno (códigos de erro, motivos de
    parada, avisos) chega à tela; tudo passa por aqui e vira frase em português. */

const CATEGORIAS = {
  sintaxe: 'sintaxe', dominio: 'domínio', precisao: 'precisão',
  aplicabilidade: 'aplicabilidade', convergencia: 'convergência', parametro: 'parâmetro',
};

/** Mensagem de erro sem o código interno: a mensagem já explica o problema. */
export function textoErro(e) {
  return `Erro de ${CATEGORIAS[e.categoria] || e.categoria}: ${e.mensagem}`;
}

const MOTIVOS = {
  'tolerancia-intervalo': 'distância máxima aos extremos do intervalo menor que a tolerância',
  'tolerancia-passo': 'passo dentro da tolerância relativa e resíduo reduzido',
  'tolerancia-residuo': 'resíduo relativo à escala inicial dentro da tolerância',
  'residuo-zero': 'f(x) resultou 0 em ponto flutuante: pode ser a raiz, mas também arredondamento ou subfluxo. Não é prova de raiz matemática exata; a estimativa disponível não é zerada.',
  'residuo-zero-no-extremo': 'um extremo do intervalo já dá f = 0 em ponto flutuante: pode ser arredondamento ou subfluxo, não é prova de raiz matemática exata',
  estagnacao: 'as iterações pararam de se mover na precisão de 64 bits sem atingir a tolerância pedida (não é convergência demonstrada)',
  'max-iter': 'limite de iterações atingido',
  ciclo: 'ciclo detectado nas iterações',
};

/** Motivo de parada em linguagem natural. */
export function textoMotivo(m) { return MOTIVOS[m] || m; }

const AVISOS = {
  'mal-condicionada': 'Matriz mal condicionada: pequenas perturbações nos dados podem mudar muito a solução.',
  'singular-numericamente': 'Matriz singular para a precisão de 64 bits: a solução não tem significado.',
  'decisao-de-posto-depende-da-tolerancia': 'A decisão sobre o posto depende da tolerância usada; o resultado é sensível a ela.',
  'infinitas-solucoes-variaveis-livres-zero': 'Há infinitas soluções; a mostrada fixa as variáveis livres em zero.',
  'sem-dominancia-diagonal-convergencia-nao-garantida': 'Sem dominância diagonal estrita: a convergência não é garantida (pode ocorrer ou não).',
  'limite-de-iteracoes': 'Limite de iterações atingido sem satisfazer o critério de parada.',
  'residuo-zero-nao-e-convergencia': 'Encerramento por resíduo nulo em ponto flutuante: NÃO é convergência demonstrada pelo critério de tolerância pedido. O ponto pode ser a raiz, mas também arredondamento ou subfluxo; julgue pelo erro estimado e, nos métodos de intervalo, pelo intervalo final.',
  'estagnacao-precisao': 'O intervalo ou o passo não diminui mais na precisão de 64 bits (valores vizinhos) e a tolerância pedida não foi atingida: a convergência pelo critério solicitado não foi demonstrada.',
  'refinamento-indisponivel': 'O refinamento h/2 colapsou na precisão de 64 bits: sem estimativa de erro por Richardson; o valor mostrado é D(h), sem refinamento.',
  'cancelamento-numerico': 'A subtração do numerador perdeu quase todos os dígitos significativos (cancelamento): o valor pode estar dominado por arredondamento. Use um h maior.',
  'passo-pequeno-residuo-grande': 'O passo ficou pequeno, mas o resíduo continua grande: o critério de parada pode estar enganando.',
  'residuo-da-inversa-alto': 'O resíduo A·A⁻¹ − I ficou alto: a inversa calculada é pouco confiável.',
  'derivada-numerica': 'Derivada calculada por diferença central (erro de truncamento O(h²) mais arredondamento).',
  'erro-de-truncamento-alto': 'A estimativa de erro da diferença finita ficou alta: o resultado pode ter poucos dígitos corretos.',
  'erro-de-truncamento-o-h': 'Esquema de primeira ordem: o erro de truncamento é proporcional a h. Prefira a diferença central quando f for suave.',
  'possivel-descontinuidade': 'O resíduo final é maior que os valores nos extremos: a função pode ter polo ou salto no intervalo, e o teorema do valor intermediário exige continuidade.',
  'tolerancia-abaixo-da-precisao': 'A tolerância é menor que a precisão de 64 bits para esses valores: pode ser impossível atingi-la.',
  'ciclo-detectado': 'As iterações entraram em ciclo.',
  'convergencia-linear-raiz-multipla-provavel': 'Convergência linear: provável raiz múltipla (a ordem quadrática de Newton não vale).',
  'extrapolacao': 'O ponto está fora do intervalo dos nós: extrapolação polinomial é pouco confiável.',
  'grau-alto': 'Grau alto (20 ou mais nós): interpolação polinomial pode oscilar (fenômeno de Runge).',
  'nos-quase-repetidos': 'Há nós quase iguais: as diferenças divididas perdem precisão.',
  'erro-nao-estimado-limite': 'O erro não foi estimado porque 2n passaria do limite de subintervalos.',
};

/** Aviso do núcleo em linguagem natural. */
export function textoAviso(a) { return AVISOS[a] || a; }

/** Erro, resíduo ou passo igual a zero não é "zero matemático": é zero na precisão dupla. */
export function textoMedida(v, formatado) {
  return v === 0 ? '0 (na precisão dupla)' : formatado;
}

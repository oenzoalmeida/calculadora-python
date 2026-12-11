export { ErroNumerilab, CATEGORIAS } from './errors.js';
export { formatarNumero, distanciaUlp, comparar, EPS } from './formatacao.js';
export {
  tokenizar, compilar, avaliar, avaliarExpressao, criarFuncao, paraTexto, etapas,
  MAX_EXPRESSAO, MAX_PROFUNDIDADE, MAX_NOS, ARIDADE,
} from './parser.js';
export { bissecao, newton, secante, falsaPosicao, ordemObservada } from './raizes.js';
export { trapezios, simpson } from './integracao.js';
export { lagrange, newtonDiferencasDivididas, nosIgualmenteEspacados, nosChebyshev } from './interpolacao.js';
export { resolverGauss, gaussSeidel, diagonalDominante, normaInfVetor, normaInfMatriz, determinante, inversa, gaussJordan } from './algebra-linear.js';
export { derivadaNumerica } from './derivacao.js';
export {
  comoMatriz, comoVetor, somarMatrizes, subtrairMatrizes, multiplicarEscalar, transposta,
  multiplicarMatrizes, matrizVetor, produtoEscalar, normaVetor,
} from './matrizes.js';

# Fundamentação matemática

Este documento registra os teoremas e as hipóteses em que cada método do NumeriLab se apoia. As
ordens teóricas citadas valem somente sob as hipóteses indicadas; os experimentos em
EXPERIMENTOS.md medem o que acontece dentro e fora delas. Referências completas em
REFERENCIAS.md.

## 1. Raízes de funções

### Bisseção
Teorema do valor intermediário: se f é contínua em [a, b] e f(a)·f(b) < 0, existe r em (a, b) com
f(r) = 0. A cada passo o intervalo é cortado ao meio, então |x_k − r| ≤ (b − a)/2^(k+1).
Hipóteses: continuidade e mudança de sinal. Ordem: linear, razão 1/2 garantida para a cota do erro
(o erro ponto a ponto não é monotônico; veja o experimento 2). Sem mudança de sinal o método nem é
aplicável: o NumeriLab recusa com o código `sem-mudanca-de-sinal` em vez de devolver um número sem
sentido.

### Newton-Raphson
Pela expansão de Taylor, e_{k+1} ≈ (f''(r) / 2 f'(r)) · e_k² quando f'(r) ≠ 0 (raiz simples):
convergência quadrática. Hipóteses: f ∈ C² perto da raiz, chute inicial suficientemente próximo.
Fora dessas hipóteses o método pode divergir ou ciclar, e em raiz múltipla (f'(r) = 0) a ordem costuma cair
para linear. O NumeriLab detecta derivada nula ou quase nula (`derivada-nula`), ciclo de dois passos (`ciclo-detectado`) e retorno sem convergência no limite (`limite-de-iteracoes`).

### Secante
Substitui f'(x_k) pela diferença dividida (f(x_k) − f(x_{k−1})) / (x_k − x_{k−1}). Sob as mesmas
hipóteses de Newton com raiz simples, a ordem é o número de ouro (1 + √5)/2 ≈ 1,618. Custa uma
avaliação de f por iteração, contra duas de Newton (f e f'), o que pode dar mais trabalho por
avaliação, menos por iteração. Os mesmos detectores de estagnação e denominador nulo se aplicam.

### Falsa posição (regula falsi, variante Illinois)
Sob as mesmas hipóteses da bisseção (f contínua, f(a)·f(b) < 0), a reta pelos pontos (a, f(a)) e
(b, f(b)) cruza o eixo em c = (a·f(b) − b·f(a)) / (f(b) − f(a)), que substitui o extremo de mesmo
sinal. A convergência é superlinear em raiz simples, mas um extremo pode ficar fixo quando a
curvatura é forte: a variante Illinois divide à metade o valor de f no extremo repetido, o que
garante que nenhum lado trave (a prova clássica está em Dahlquist e Björck, referência 2). Aqui a
parada principal é por resíduo: |f(c)| ≤ tol·max(|f(a₀)|, |f(b₀)|). Resíduo pequeno implica erro
pequeno apenas quando |f'| não é pequena na raiz; perto de raízes múltiplas essa leitura engana, e
o Laboratório compara o erro em relação à referência em cada caso.

## 2. Integração

### Trapézios compostos
Erro: −(b − a) h² f''(ξ) / 12, com h = (b − a)/n. Ordem 2, hipótese f ∈ C².

### Simpson composto
Erro: −(b − a) h⁴ f⁗(ξ) / 180, n par. Ordem 4, hipótese f ∈ C⁴.

Fora das hipóteses as ordens caem: √x em [0, 1] não tem derivada limitada em 0 e as ordens medidas
caem para ≈1,5; |x − 0,3| tem bico e a ordem medida de Simpson cai para ≈2 (experimento 3). A
ordem teórica não é uma propriedade da fórmula, é uma propriedade da fórmula aplicada a uma classe
de funções.

## 2a. Derivação numérica

A diferença central (f(x + h) − f(x − h)) / 2h tem erro de truncamento O(h²) para f ∈ C³; as
unilaterais (progressiva e regressiva) têm O(h). Em ponto flutuante soma-se o erro de
arredondamento: subtrair valores quase iguais perde dígitos, com magnitude ≈ ε·|f|/h. O erro total
tem um mínimo onde os dois termos se equilibram, o que dá h ≈ ε^(1/3)·max(1, |x|) no central e
h ≈ √ε nos unilaterais; diminuir h além disso piora o resultado. No esquema central, a estimativa
de Richardson compara D(h) e D(h/2) e devolve o valor refinado: é estimativa empírica, não cota
garantida, e vale sob suavidade local. Não há derivação simbólica: a derivada é sempre aproximada.

## 3. Interpolação

Unicidade: por n + 1 pontos com abscissas distintas passa exatamente um polinômio de grau ≤ n.
Lagrange e Newton com diferenças divididas calculam o mesmo polinômio por caminhos diferentes;
em aritmética exata dariam o mesmo valor, em ponto flutuante diferem por arredondamento, e o
experimento 1 mostra que nenhuma das formas domina a outra em geral.

Erro de interpolação: f(x) − P(x) = f⁽ⁿ⁺¹⁾(ξ(x)) / (n+1)! · ∏(x − x_i). A cota depende de duas
coisas: a derivada de ordem n+1 de f e o produto dos (x − x_i). Nós igualmente espaçados concentram
o produto perto das bordas e, para funções como 1/(1 + 25x²) (Runge), o erro cresce com n. Nós de
Chebyshev minimizam o máximo do produto e controlam o fenômeno (experimento 1). Pontos repetidos
tornam o problema impossível e são recusados (`pontos-repetidos`).

## 4. Álgebra linear

### Eliminação de Gauss com pivoteamento parcial
Sempre que A é não singular, o pivoteamento parcial encontra pivô não nulo em cada coluna e resolve
Ax = b com custo (2/3)n³ + O(n²). A estabilidade é medida pelo crescimento dos elementos; na
prática o pivoteamento parcial é considerado estável. Pivôs abaixo da tolerância são descartados na estimativa de posto; o sistema pode ser indeterminado ou incompatível. Perto do limiar, o NumeriLab registra `decisao-de-posto-depende-da-tolerancia`.

### Condicionamento
cond(A) = ‖A‖·‖A⁻¹‖ mede quanto a solução pode amplificar perturbações nos dados:
‖Δx‖/‖x‖ ≲ cond(A)·(‖ΔA‖/‖A‖ + ‖Δb‖/‖b‖). Resíduo pequeno (‖b − A x̂‖) não implica solução próxima
quando cond(A) é grande; a relação é ‖x − x̂‖/‖x‖ ≤ cond(A)·‖r‖/‖b‖. Para matrizes quadradas de posto completo, o NumeriLab estima cond∞ via inversa. Também devolve o resíduo relativo e um aviso `mal-condicionada` quando cond∞ > 1e8 (experimento 4).

### Gauss-Jordan e inversa
Reduzir [A | b] à forma escalonada reduzida (cada pivô igual a 1 e único não nulo da coluna) dá a
mesma classificação por posto da eliminação comum e a solução sem retrosubstituição. Aplicado a
[A | I], o mesmo processo produz A⁻¹ quando o posto é completo. O determinante sai de graça da
eliminação: é o produto dos pivôs, com o sinal das trocas de linha; um pivô abaixo da tolerância
marca singularidade numérica e zera o determinante. A inversa calculada vem sempre acompanhada do
resíduo ‖A·A⁻¹ − I‖∞ e de cond∞(A) = ‖A‖∞·‖A⁻¹‖∞: são eles que dizem quanto da inversa se pode
confiar, não o determinante. det(A) pequeno não prova singularidade (depende da escala de A), e
det(A) grande não prova bom condicionamento.

### Gauss-Seidel
Iterativo: decompõe A = D − L − U e itera x ← (D − L)⁻¹ (U x + b). Converge para todo chute
inicial se A é estritamente diagonal dominante (critério de Sassenfeld/linhas, suficiente) ou se A
é simétrica definida positiva (teorema de Ostrowski-Reich). Fora dessas condições pode divergir, e o
experimento 5 mostra um caso de cada tipo. Critérios de parada: passo relativo ‖x^{k+1} − x^k‖∞ <
tolerância ou limite de iterações; divergência detectada se ‖x‖∞ supera o limite implementado ou se um iterado deixa de ser finito.

## 5. Ponto flutuante

IEEE 754 binário duplo: 52 bits de mantissa, ε ≈ 2,22e-16. Toda operação arredonda, e erros
relativos se acumulam na ordem de n·ε em somas de n termos. Cancelamento (subtração de números
quase iguais) amplifica erros anteriores; overflow e underflow saturam ou zeram grandezas. O
NumeriLab mede distância em ULP (unidades na última posição) contra referências mpmath de 60
dígitos, rejeita resultados não finitos (`nao-finito`) e documenta os pisos de
arredondamento em vez de escondê-los.

## O que o programa chama de convergência

`convergiu` é True somente quando o critério de tolerância pedido foi demonstrado pelo método:
distância máxima aos extremos do intervalo do intervalo, passo ou resíduo na escala de f dentro da tolerância. Dois
encerramentos comuns NÃO são convergência e vêm com `convergiu` False e aviso próprio: resíduo
nulo em ponto flutuante (`residuo-zero`, `residuo-zero-no-extremo`), que pode ser arredondamento
ou subfluxo longe da raiz, e parada por precisão esgotada (`estagnacao`), quando o intervalo ou o
passo não diminui mais em double sem atingir a tolerância. As hipóteses acima são o que permite
ligar cada critério a uma conclusão sobre a raiz; fora delas, o programa reporta o que observou,
sem prometer o que não pode demonstrar.

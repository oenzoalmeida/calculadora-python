# Algoritmos e complexidade

Doze métodos numéricos e um módulo de operações com matrizes, implementados do zero em Python
(`numerilab/`) e espelhados em JavaScript puro (`web/numerilab/`). Pseudocódigo abstrai a detecção
de erros; os códigos de erro estão em FUNDAMENTACAO.md e no módulo `errors`.

## 1. Bisseção

    entrada: f, a, b com f(a)·f(b) < 0, tol, max_iter
    fa ← f(a)
    para k = 1..max_iter:
        m ← a + (b − a)/2            (* forma estável, evita overflow em a+b *)
        fm ← f(m)
        se m = a ou m = b: pare: precisão esgotada (motivo «estagnacao» se a distância máxima aos extremos do intervalo
            ainda não atende à tolerância; «tolerancia-intervalo» se atende)
        se fm = 0: retorne m com motivo «resíduo nulo em ponto flutuante» (*)
        se (b − a)/2 < tol: retorne m
        se sinal(fa) = sinal(fm): a ← m; fa ← fm
        senão: b ← m
    retorne sem convergência: max-iter

Complexidade: O(log((b−a)/tol)) iterações, uma avaliação de f por iteração.

## 2. Newton-Raphson

    x ← x0
    para k = 1..max_iter:
        fx ← f(x); dfx ← f'(x)
        se dfx = 0: erro derivada-nula
        passo ← fx / dfx
        x ← x − passo
        se passo = 0: pare: precisão esgotada («tolerancia-residuo» se |fx| já atende à
            tolerância na escala de f; «estagnacao» se não atende)
        se |passo| ≤ tol·max(1, |x|) e o resíduo normal relativo à escala inicial ≤ √tol: retorne x
    retorne sem convergência: max-iter

Ordem 2 em raiz simples (hipóteses em FUNDAMENTACAO). O critério de parada é relativo ao tamanho
de x para não exigir precisão impossível em raízes grandes.

## 3. Secante

    dados x0, x1
    para k = 1..max_iter:
        denominador ← f(x1) − f(x0)
        se denominador = 0: erro secante-horizontal
        x2 ← x1 − f(x1)·(x1 − x0)/denominador
        se |x2 − x1| ≤ tol·max(1, |x2|) e o resíduo normal relativo à escala inicial ≤ √tol: retorne x2
        x0 ← x1; x1 ← x2

Ordem ≈ 1,618 em raiz simples. Uma avaliação nova de f por iteração. Passo nulo sem resíduo
pequeno o bastante encerra com motivo «estagnacao», como em Newton.

## 4. Trapézios compostos

    h ← (b − a)/n
    s ← (f(a) + f(b))/2 + Σ_{i=1}^{n−1} f(a + i·h)
    retorne h·s

Custo O(n) avaliações. Erro O(h²) sob f ∈ C².

## 5. Simpson composto

    exige n par
    h ← (b − a)/n
    s ← f(a) + f(b) + 4·Σ f(a + (2i−1)h) + 2·Σ f(a + 2i·h)
    retorne h·s/3

Custo O(n) avaliações. Erro O(h⁴) sob f ∈ C⁴. n ímpar é recusado (`parametro-invalido`), não corrigido em
silêncio.

## 6. Lagrange

    P(x) = Σ_i y_i · Π_{j≠i} (x − x_j)/(x_i − x_j)

Custo O(n²) por avaliação. Abscissas repetidas são recusadas (`pontos-repetidos`).

## 7. Newton com diferenças divididas

    tabela[i][0] ← y_i
    para j = 1..n: tabela[i][j] ← (tabela[i][j−1] − tabela[i−1][j−1]) / (x_i − x_{i−j})
    avaliação: esquema de Horner aninhado sobre os coeficientes da diagonal

A montagem é O(n²), e Horner, isoladamente, é O(n). A API atual remonta os coeficientes a cada chamada, portanto uma chamada inteira custa O(n²). Reutilizar os coeficientes em avaliações futuras evitaria essa montagem.

## 8. Eliminação de Gauss com pivoteamento parcial

    para cada coluna k:
        escolha a linha com maior |a_ik|, i ≥ k   (* pivô *)
        se |pivô| ≤ tolerância: pule a coluna e classifique pelo posto
        troque as linhas; zere a coluna abaixo do pivô
    retrosubstituição
    calcule resíduo relativo ‖b − A x̂‖∞/(‖A‖∞‖x̂‖∞ + ‖b‖∞) e cond∞(A)

Custo (2/3)n³ + O(n²) para a fatoração; cond∞ por Gauss-Jordan em O(n³), se quadrada e de posto completo.

## 9. Gauss-Seidel

    repita:
        para i = 1..n:
            x_i ← (b_i − Σ_{j<i} a_ij x_j^{novo} − Σ_{j>i} a_ij x_j^{velho}) / a_ii
        se ‖x^{novo} − x^{velho}‖∞ < tol: convergiu
        se x não for finito ou exceder o limite de norma: divergencia
    até max_iter

Custo O(n²) por iteração. Convergência garantida sob dominância diagonal estrita ou A simétrica
definida positiva (FUNDAMENTACAO, seção 4). Nono método do escopo: a auditoria deixou a lista
aberta e esta escolha complementa a eliminação de Gauss com um método iterativo, permitindo
comparar direto vs iterativo no módulo de álgebra linear.

## 10. Falsa posição (variante Illinois)

    dados f, a, b com f(a)·f(b) < 0, tol, max_iter
    para k = 1..max_iter:
        c ← combinação ponderada dos extremos, com pesos normalizados dos resíduos
        se c coincide com um extremo: tente o ponto médio
        fc ← f(c)
        se c = a ou c = b: pare: precisão esgotada (mesma regra da bisseção)
        se fc = 0: retorne c com motivo «resíduo nulo em ponto flutuante» (*)
        atualize o extremo de mesmo sinal que fc
        se o mesmo lado se repete: divida à metade o peso do outro lado   (* Illinois *)
        se a distância máxima aos extremos < tol: retorne c por intervalo
        se fc é normal e |fc|/max(|fa₀|, |fb₀|) ≤ tol: retorne c por resíduo
    retorne sem convergência: max-iter

A falsa posição clássica pode travar um extremo quando a curvatura é forte (ex.: x^10 − 1 em
[0, 2]); a variante Illinois corta pela metade o peso do lado repetido e recupera a convergência
superlinear. A parada é por resíduo (|f(c)| pequeno) ou por distância máxima aos extremos do intervalo, com motivos distintos, `tolerancia-residuo` e `tolerancia-intervalo`. Custo: uma avaliação de f por iteração.

(*) «Resíduo nulo em ponto flutuante» vale para todos os métodos de raízes: f(x) = 0 em double
NÃO prova raiz matemática exata. O zero pode vir de arredondamento ou de subfluxo: o caso de
regressão `(x−0.1)·1e-320` zera o resíduo a ~1e-4 da raiz, porque 0,1 decimal não é representável
e o produto perde toda a magnitude. O método para (não há como melhorar o resíduo), mas o motivo
`residuo-zero` (ou `residuo-zero-no-extremo`) nunca declara exatidão, e o erro estimado NÃO é
zerado: fica a última estimativa do método (distância máxima aos extremos do intervalo ou último passo), ou fica sem estimativa
(None) se o zero já aparece no ponto inicial. Esse encerramento NÃO é convergência: `convergiu` é
True somente quando o critério de tolerância pedido foi demonstrado (intervalo, passo ou resíduo
na escala de f), então os casos `residuo-zero*` vêm com `convergiu` False e o aviso
`residuo-zero-nao-e-convergencia`. Da mesma forma, quando o intervalo ou o passo não diminui mais
na precisão de 64 bits sem atingir a tolerância, o motivo é `estagnacao` (com `convergiu` False e
o aviso `estagnacao-precisao`): o programa não apresenta como convergência o que não demonstra.

## 11. Derivação numérica por diferenças finitas

    central:      f'(x) ≈ (f(x + h) − f(x − h)) / 2h        (truncamento O(h²))
    progressiva:  f'(x) ≈ (f(x + h) − f(x)) / h             (truncamento O(h))
    regressiva:   f'(x) ≈ (f(x) − f(x − h)) / h             (truncamento O(h))

h padrão: raiz cúbica de ε vezes max(1, |x|) para o esquema central (equilíbrio entre truncamento
e cancelamento). No central o valor devolvido é o refinado com h/2, e o erro é estimado por
Richardson de forma coerente com o valor devolvido: com Δ = D(h/2) − D(h), o erro da aproximação
ORIGINAL D(h) é ≈ 4|Δ|/3 e o da REFINADA D(h/2), que é a devolvida, é ≈ |Δ|/3; o campo
`erro_estimado` traz |Δ|/3. As diferenças usam a distância efetiva entre os pontos arredondados. Custo: duas avaliações (quatro no central com estimativa).

Três diagnósticos protegem a derivação (regressões da auditoria AUD-NL-02):
se x + h ou x − h coincide com x em double, os pontos não são distintos e a fórmula não mede
variação: a chamada é recusada com `passo-nao-representavel` (o caso h = 1e-20 em x = 1 devolvia
0 para a derivada de f(x) = x, que vale 1); se o refinamento h/2 colapsa, o valor fica D(h), o
erro vem sem estimativa e o aviso é `refinamento-indisponivel`; se o numerador perde quase todos
os dígitos por cancelamento, o aviso é `cancelamento-numerico`.

## 12. Gauss-Jordan (forma escalonada reduzida)

    para cada coluna c:
        escolha o maior pivô em módulo nas linhas livres   (* pivoteamento parcial *)
        se |pivô| ≤ tolerância: pule a coluna (posto incompleto)
        normalize a linha do pivô; zere a coluna em TODAS as outras linhas
    classifique pelo posto; leia a solução direto da coluna b

Mesma classificação da eliminação de Gauss (determinado, indeterminado, incompatível), com a
matriz reduzida à forma escalonada: cada pivô é 1 e é o único valor não nulo da coluna. Custo
O(n³), com mais operações que a eliminação comum; o ganho é didático (solução geral à vista) e a
base da inversão. Resíduo e resíduo relativo calculados como na eliminação.

## 13. Matrizes e vetores

    soma/subtração/escalar: elemento a elemento, O(mn), exato a menos de arredondamento por entrada
    multiplicação A·B: O(mkn); cada elemento é uma soma de produtos (arredondamento por soma)
    matriz × vetor: O(mn); produto escalar e normas (1, 2, ∞) com soma compensada
    transposta: troca de índices, exata
    determinante: produto dos pivôs da eliminação com pivoteamento, O(n³)
    inversa: Gauss-Jordan sobre [A | I], O(n³); devolve resíduo ‖A·A⁻¹ − I‖∞ e cond∞(A)

A inversa é recusada com o código `singular` quando um pivô nulo aparece dentro da tolerância.
Avisos: `mal-condicionada` (cond∞ > 1e8), `singular-numericamente` (cond∞ ≥ 1/ε) e
`residuo-da-inversa-alto`.

## Contagem de operações

Os interpoladores devolvem `operacoes`, contagem aritmética que inclui a construção dos coeficientes, o que permite conferir as complexidades acima empiricamente (experimento 1 usa
isso para Lagrange vs Newton).

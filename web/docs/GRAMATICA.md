# Gramática do avaliador

O analisador usa descida recursiva em Python e JavaScript e interpreta a árvore diretamente, sem executar código a partir do texto. A gramática EBNF descreve os tokens após normalizar os símbolos `−`, `×` e `÷` para `-`, `*` e `/`.

```ebnf
expressao = soma ;
soma      = produto , { ("+" | "-") , produto } ;
produto   = unario , { ("*" | "/") , unario } ;
unario    = ("+" | "-") , unario | potencia ;
potencia  = primario , [ "^" , unario ] ;
primario  = numero | identificador | chamada | "(" , soma , ")" ;
chamada   = identificador , "(" , [ soma , { ("," | ";") , soma } ] , ")" ;
numero    = mantissa , [ ("e" | "E"), [ "+" | "-" ] , digitos ] ;
mantissa  = digitos , [ "." , [ digitos ] ] | "." , digitos ;
digitos   = digito , { digito } ;
identificador = (letra | "_") , { letra | digito | "_" } ;
```

`letra` é ASCII, `digito` é `0` a `9`. Espaço, tabulação e quebra de linha são ignorados entre tokens. Não há multiplicação implícita. Identificadores são sensíveis a maiúsculas e minúsculas. Use ponto para decimais (`.5`, `2.`, `1.2e-3`) e vírgula ou ponto e vírgula para separar argumentos (`min(1.2; 3)`). `1,2` fora de uma chamada é recusado. A calculadora **básica** preserva sua vírgula decimal.

A potência associa à direita e vence o sinal à sua esquerda: `-2^2 = -4`, `2^3^2 = 512`, `2^-2 = 0.25`. Para elevar o número negativo: `(-2)^2 = 4`. Multiplicação e divisão associam à esquerda, assim como soma e subtração.

Constantes: `pi`, `e`, `tau`. Funções de um argumento: `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sinh`, `cosh`, `tanh`, `exp`, `ln`, `log10`, `log2`, `sqrt`, `abs`, `floor`, `ceil`, `sign`, `rad`, `deg`. `atan2(y,x)` exige dois. `min` e `max` exigem pelo menos dois. Os nomes de variáveis vêm do contexto de avaliação.

Limites: 500 caracteres (`expressao-longa`), 64 níveis de aninhamento sintático (`aninhamento-excessivo`) e 256 nós na árvore (`complexidade-excessiva`). A avaliação é recursiva sobre essa árvore limitada. Entre os erros estão `caractere-invalido`, `numero-malformado`, `parentese-nao-fechado`, `virgula-decimal` e `aridade-invalida`. Erros de sintaxe incluem a posição quando disponível.

# Arquitetura e decisões (ADRs)

## Visão geral

    numerilab/            núcleo Python puro (sem dependências em runtime)
    web/numerilab/        espelho JavaScript puro, mesmos algoritmos e mesmas chaves de resultado
    web/ui/               painéis da interface (carregamento preguiçoso por aba)
    web/index.html        página única estática, seis módulos em abas ARIA
    tests/                testes Python (unittest) e JS (node --test) + tabela mpmath compartilhada
    experimentos/         script que mede e gera EXPERIMENTOS.md
    web/docs/           esta documentação (servida junto com a aplicação)
    ferramentas/          gerar_referencias.py (regenera a tabela mpmath)

Sem backend, sem banco, sem autenticação, sem build: a página é estática e roda abrindo o
index.html via servidor de arquivos, exatamente como a calculadora original. A publicação continua
sendo Firebase Hosting, inalterada nesta fase.

## ADR 1: implementação dupla Python + JavaScript

Contexto: o legado é Python (Tkinter) e o produto visível é a página web. Opções: (a) só JS;
(b) só Python com Pyodide; (c) dupla implementação. Decisão: (c). O núcleo Python serve à
validação científica (mpmath, experimentos, CI rápida) e o JS roda no navegador sem instalação. O
custo (manter duas implementações) é controlado pela tabela compartilhada de casos: as duas
implementações são testadas contra os mesmos valores de referência e as mesmas tolerâncias, e os
testes comparam as chaves de resultado uma a uma.

## ADR 2: Pyodide rejeitado

Pyodide rodaria o núcleo Python no navegador, mas adiciona o download do runtime e atraso de
inicialização, uma dependência externa pesada e quebra o princípio de página estática mínima. O
espelho JS puro tem zero dependências e dispensa o carregamento desse runtime. Registrado como alternativa
considerada e rejeitada.

## ADR 3: Web Worker adotado para o laboratório comparativo

Os painéis de cálculo direto respondem em microssegundos e rodam na thread principal. O laboratório
comparativo e os benchmarks varrem malhas e repetem métodos, chegando a centenas de milissegundos;
para não congelar a interface, rodam em `web/ui/lab-worker.js` (Worker de módulo, mesma origem).
Decisão: adotado onde o custo é real, evitado onde seria complexidade sem benefício. O painel
degrada para cálculo síncrono se Worker não existir.

## ADR 4: nono método = Gauss-Seidel

O Complemento 01 pede nove métodos e fixa oito (bisseção, Newton, secante, trapézios, Simpson,
Lagrange, Newton diferenças divididas, eliminação de Gauss). A auditoria não fixou a lista; a
escolha do nono ficou aberta. Decisão: Gauss-Seidel, por complementar a eliminação de Gauss com um
método iterativo e alimentar a comparação direto vs iterativo. Registrado aqui e no relatório final
para a auditoria validar ou trocar.

## ADR 5: limites do parser (500 / 64 / 256)

Entrada máxima de 500 caracteres, aninhamento máximo de 64 e 256 nós. São limites muito acima de
qualquer uso didático e impedem estouro de pilha, laços longos e consumo de memória por entradas
hostis ou acidentais. A avaliação percorre a árvore de tamanho limitado.

## ADR 6: herança da identidade visual própria

O tema "papel milimetrado" (fundo claro com grade sutil, tinta azul-escura, serifadas do sistema)
foi criado para o NumeriLab, sem fontes nem bibliotecas externas, respeitando CSP estrita (sem
estilo inline, sem scripts externos). A calculadora básica original foi preservada funcionalmente e
revestida com o mesmo tema; os formatos de exibição diferentes entre Tkinter e web são decisão
intencional do proprietário e foram mantidos.

## ADR 7: validação com NumPy/SciPy/mpmath só nos testes

Os algoritmos são todos próprios. As bibliotecas entram apenas como oráculo independente em testes
e experimentos, jamais no caminho de cálculo. Isso preserva o objetivo didático (algoritmos
visíveis, linha a linha) sem abrir mão de validação forte.

## ADR 6: Complemento 02, apresentação matemática e novos métodos

Contexto: o Complemento 02 pediu falsa posição, derivação numérica, Gauss-Jordan e operações com
matrizes, além de corrigir a apresentação dos resultados. Decisões: (a) falsa posição na variante
Illinois, porque a clássica trava um extremo em funções com curvatura forte; (b) parada por
resíduo na falsa posição, com o motivo mostrado na interface; (c) inversa sempre acompanhada de
resíduo e condicionamento, nunca sozinha; (d) nenhum identificador interno (códigos de erro,
motivos de parada, avisos) na tela: `web/ui/textos.js` traduz tudo para português; (e) zero de
erro ou resíduo aparece como "0 (na precisão dupla)", porque zero em double não é zero matemático;
(f) qualquer edição de parâmetro marca o resultado exibido como desatualizado até nova execução,
sem apagar o valor antigo.

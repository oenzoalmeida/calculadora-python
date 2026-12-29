# Rastreabilidade dos requisitos

Matriz requisito → implementação → verificação. ACAD-01.01, Complementos 01, 02 e 03 e integração
das etapas. Os hashes e os nomes de arquivo das entregas de 10/12/2026 constam no relatório final
(NumeriLab-relatorio.pdf) e em NumeriLab-importacao.md. O estado integrado está em PUBLICACAO.md.

## Complemento 01 (base do NumeriLab)

| Requisito | Implementação | Verificação |
| --- | --- | --- |
| Núcleo Python puro, sem dependências em runtime | `numerilab/` | test_numerilab_nucleo.py testa que o núcleo não importa interface |
| Espelho JavaScript puro | `web/numerilab/` | mesma tabela de casos roda nos dois lados |
| Oito métodos fixos + um aberto | bisseção, Newton, secante, trapézios, Simpson, Lagrange, Newton diferenças divididas, eliminação de Gauss; nono: Gauss-Seidel (ADR 4) | testes de tabela e de núcleo |
| Calculadora original preservada | `calculadora.py`, `main.py`, `web/app.js`, `web/calculator.js` | testes calculator (Python e JS), smoke de interface |
| Referências independentes | tabela mpmath 60 dígitos em `tests/casos-numerilab.json` | test_numerilab_tabelas.py, tests/numerilab.test.mjs |
| Documentação | `web/docs/` (fundamentação, algoritmos, arquitetura, estabilidade, limitações, experimentos, gramática, referências), fonte única servida junto com a aplicação | revisão de texto da entrega |
| Seis módulos na página | abas em `web/index.html` e `web/ui/` | ferramentas/testar_interface.mjs |
| Trabalho em etapas revisáveis | branches `acad/numerilab-etapa-0..7` + `acad/numerilab` | roteiro em PUBLICACAO.md |
| Sem merge, sem produção, sem renomear | nenhuma ref remota criada pelo assistente | verificação de 10/12/2026 no relatório |

## Complemento 02 (extensão e apresentação)

| Requisito | Implementação | Verificação |
| --- | --- | --- |
| Falsa posição | `falsa_posicao` (variante Illinois), parada por resíduo | casos na tabela compartilhada; teste Illinois em x^10 − 1; painel Métodos e Laboratório |
| Derivação numérica | `derivada_numerica` (central, progressiva, regressiva), Richardson no central | casos na tabela contra mp.diff; testes de ordem central > unilateral; painel Métodos |
| Gauss-Jordan | `gauss_jordan` com RREF e classificação por posto | mesmas tabelas da eliminação rodam nos dois métodos; opção no painel Álgebra linear |
| Operações com matrizes e vetores | `numerilab/matrizes.py`, `web/numerilab/matrizes.js` | 11 casos na tabela compartilhada; painel Álgebra linear |
| Determinante, transposição, inversão | `determinante`, `transposta`, `inversa` com resíduo e condicionamento | tabela compartilhada; singular recusada com código próprio; painel Álgebra linear |
| Erro verdadeiro vs estimado vs resíduo | rótulos explícitos nos painéis; Laboratório mede erro em relação à referência | smoke de interface; inspeção visual das capturas |
| Igualdade em float não é raiz exata | motivos `residuo-zero` e `residuo-zero-no-extremo` exibidos como «f(x) resultou 0 em ponto flutuante... não é prova de raiz matemática exata»; erro estimado nunca zerado nesses casos | regressão com subfluxo `(x−0.1)·1e-320` nos dois lados; smoke; varredura de identificadores |
| Zeros e motivos de parada | `textoMedida` ("0 (na precisão dupla)") e `textoMotivo` em `web/ui/textos.js` | smoke; captura shot-metodos-1280 |
| Nenhum identificador interno na UI | `web/ui/textos.js` traduz códigos, categorias, motivos e avisos | varredura automatizada nos 6 módulos em 390 e 320 px |
| Resultado desatualizado ao mudar parâmetros | `marcarAoEditar` em `web/ui/dom.js`, aplicado nos 5 painéis dinâmicos | asserção no smoke; captura shot-cientifica-desatualizado-1280 |
| Refinamento visual dos 6 módulos | cabeçalho mais baixo, grade de fundo mais suave, navegação móvel em 3 colunas, seletores sem texto cortado, tabelas com dígitos tabulares | capturas desktop 1280 e móveis 390/320 de todos os módulos; contraste medido ≥ 4,5:1 |
| Auditoria de textos | revisão de README, docs e strings da UI nesta etapa | lista de arquivos no relatório final |
| Equivalência Python × JavaScript | mesma tabela de casos roda nos dois lados, sem ajuste de testes para aprovar | 103 testes Python, 62 testes JS, 24 testes da calculadora legada (com stub de tkinter) |

## Revisão do Complemento 02 (etapa 9)

| Requisito | Implementação | Verificação |
| --- | --- | --- |
| Zero em float não é exatidão, em todo lugar | motivos renomeados para `residuo-zero`/`residuo-zero-no-extremo` no núcleo Py/JS; erro estimado preservado (meia-largura ou último passo) ou None sem passo anterior; textos em `textos.js`; ALGORITMOS e LIMITACOES atualizados | regressão `(x−0.1)·1e-320` em `test_numerilab_extremos.py` e `numerilab.test.mjs`: para com resíduo 0 a ~1e-4 da raiz, motivo sem exatidão, erro > 0 |
| Só operandos relevantes por operação | `acomodarOperacao` em `web/ui/algebra.js`: B só em A+B/A−B/A·B, escalar c só em c·A, coluna laranja só nas operações com vetor (só v na norma); rótulos dinâmicos | asserções no smoke; capturas algebra-matrizes em 1280/390/320 |
| Campos dentro do cartão em telas estreitas | grade de matrizes com células mínimas fixas e rolagem interna em ≤560 px | asserção de largura sem rolagem de página em 390/320 no smoke; capturas |
| Aviso de desatualizado legível | opacidade aplicada por filho (`.desatualizado > :not(.aviso-desatualizado)`), aviso em peso 600 sem esmaecer | asserção de opacidade 1 no smoke; captura shot-cientifica-desatualizado-1280 |
| Links de documentação úteis localmente e na publicação | documentação em `web/docs/`, dentro do diretório publicado; rodapé aponta para `docs/*.md`; smoke serve só `web/` (exatamente o que o Firebase publica), abre os 5 links e confere que ficam na raiz publicada | nada no GitHub foi alterado |
| Lacuna de teste da calculadora legada | tentativa documentada: tkinter ausente no ambiente; verificação do núcleo e da formatação com stub mínimo fora do repositório | `teste-calculadora-legada.txt` no ZIP; 24 testes passam; janela Tk continua não verificada e isso está escrito em LIMITACOES |
| Documentação atualizada | ALGORITMOS, FUNDAMENTACAO, ESTABILIDADE, LIMITACOES, ARQUITETURA (ADR 6), PUBLICACAO, este arquivo | revisão de texto |
| Entrega versionada, sem reusar o bundle anterior | bundle `numerilab-acad-20261210-v2.bundle`, ZIP de evidências v2, SHA-256 de ambos | relatório final |
| Aguardar auditoria antes de push definitivo | nenhuma ref remota criada; roteiro de push em PUBLICACAO.md | relatório final |

## Complemento 03 (etapa 10)

| Requisito | Implementação | Verificação |
| --- | --- | --- |
| AUD-NL-01: resíduo zero não é convergência | bisseção mantém o erro estimado e informa que a convergência não foi demonstrada; motivos `residuo-zero` e `residuo-zero-no-extremo` no núcleo Python e no espelho JS | regressão `(x−0.1)·1e-320` em `tests/test_numerilab_extremos.py` e `tests/numerilab.test.mjs` |
| AUD-NL-02: passo não representável na derivação | `derivada_numerica` rejeita o passo em que x + h = x, com diagnóstico, nas duas linguagens | testes de passo inválido e de ordem nas duas suítes |
| AUD-NL-03: documentação fora do diretório publicado | `web/docs/` é fonte única, servida junto com a aplicação | `ferramentas/testar_interface.mjs` serve só `web/` e confere os links do rodapé |
| AUD-NL-04: workflow sem testes e sem referência fixa | `deploy-firebase.yml` valida o SHA autorizado, roda as suítes Python e JS e a verificação de interface antes do deploy | leitura do workflow; execução #13, em 11/12/2026 |
| AUD-NL-05: dependências não reprodutíveis | `requirements-dev.txt` com versões fixadas e `uv.lock` | `uv pip sync` no workflow, com as referências científicas obrigatórias |

## Integração das etapas (0 a 10)

| Requisito | Implementação | Verificação |
| --- | --- | --- |
| Etapas integradas em PRs revisáveis, com o histórico preservado | PRs #27 a #31 | histórico da `main` em `77674fe` |
| CI verde na `main` | `.github/workflows/ci.yml` | execução 118, em 13/12/2026 |
| Sem renomeação antecipada | repositório `calculadora-python`; rótulos NumeriLab no PR #31 | estado do repositório na data; renomeado para `numerilab` em 29/12/2026 |
| PR #24 preservado até decisão | aberto, superado pela integração | estado do PR |
| Nenhuma tag publicada | a tag `pre-numerilab` existiu só no bundle local | `git ls-remote --tags` sem resultados |

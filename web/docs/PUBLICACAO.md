# Revisão, publicação e reversão

Este documento separa dois conceitos que envelhecem em ritmos diferentes: a revisão acadêmica de referência e a revisão publicada. Nenhum dos dois depende de reescrever este arquivo a cada publicação.

## Revisão acadêmica de referência

É o conteúdo validado da ACAD-01.01: núcleo em Python e espelho em JavaScript, interface, documentação e testes. O registro dessa validação fica em RASTREABILIDADE.md, que liga requisito, implementação e verificação. A referência não muda quando a main avança com correções que não alteram o conteúdo acadêmico.

## Revisão publicada

É a revisão que o Firebase Hosting serve no momento. Ela é identificável sem consultar este arquivo: a última execução bem-sucedida do workflow "Deploy Web (Firebase Hosting)" na main guarda o SHA publicado, e o registro do Hosting guarda a versão entregue.

- Execuções do workflow: https://github.com/oenzoalmeida/calculadora-python/actions/workflows/deploy-firebase.yml

## Situação da etapa

A etapa está integrada à main e publicada. A documentação em `web/docs/` é servida junto com a aplicação. O que distingue a revisão publicada da referência acadêmica é o registro da execução do deploy, não um SHA escrito aqui.

## Reverter uma publicação

Republicar pelo mesmo workflow a revisão anterior, identificada no histórico de execuções. Não redefina nem force o histórico da `main`.

## Documentação a partir da interface

A documentação mora em `web/docs/`, dentro da pasta que o Firebase publica: fonte única, sem cópias. Os links do rodapé (`Algoritmos`, `Fundamentação`, `Estabilidade`, `Limitações`, `Experimentos`) funcionam tanto localmente quanto na aplicação publicada. Para conferir localmente exatamente o diretório que o Firebase publica, na raiz do clone, sirva só a pasta `web/`:

```bash
python3 -m http.server 8000 --directory web
# navegador em http://localhost:8000/index.html
```

## Calculadora legada (Tkinter)

Os 24 testes de `tests/test_calculadora.py` passaram na v4 com Tkinter real em Python 3.10 e 3.13. A janela abriu em um monitor virtual. A CI usa Python gerenciado com Tcl/Tk e verifica sua disponibilidade antes dos testes.

## Workflow de publicação

O workflow foi atualizado na etapa 10: antes de qualquer deploy ele instala as dependências de validação (incluindo Tkinter), exige a suíte Python completa com as referências científicas obrigatórias, os dois conjuntos de testes JavaScript e a verificação da interface sobre exatamente o diretório publicado. O deploy exige um SHA completo autorizado separadamente no acionamento manual em `main`. O SHA deve ser o do evento e dos checkouts da validação e do deploy. Se a ponta de `main` na hora do acionamento for diferente, o workflow para antes dos testes e da autenticação. O workflow mantém a autenticação keyless por Workload Identity Federation. Use um canal Firebase isolado e gratuito só depois de confirmar que a identidade WIF permite o canal e que o fluxo não aponta para `live`. Não há URL de prévia. Publicação de outra revisão, renomeação do repositório e exclusão de branches exigem autorização separada.

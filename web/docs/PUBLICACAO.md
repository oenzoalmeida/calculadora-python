# Revisão, publicação e reversão

As onze etapas cumulativas (0 a 10) foram integradas à `main` pelos PRs #27 a #31, com a `main` em `77674fe432764391c6f27577805a219c7645708b` (13/12/2026). A etapa 8 corresponde ao Complemento 02 (novos métodos, apresentação matemática e refinamento visual), a etapa 9 às correções da revisão do Complemento 02 e a etapa 10 às correções da auditoria independente (Complemento 03: convergência, derivação, documentação na hospedagem, workflow e reprodutibilidade). A CI passou na `main` em 13/12/2026 (execução 118).

## Estado atual

- `main`: `77674fe`, com as onze etapas integradas em PRs revisáveis e o histórico preservado.
- Publicação: o último deploy registrado é o #13, de 11/12/2026, sobre a revisão `0b05090`. Os commits seguintes (#30 e #31) alteraram `main.py`, `README.md`, `numerilab/desktop.py`, testes e `pyproject.toml`, sem tocar em `web/`. O conteúdo publicado de `web/` já é o do NumeriLab, com a documentação em `web/docs/`. Não houve deploy acionado com o SHA atual da `main`.
- Prévia: suspensa até confirmar que a identidade WIF permite um canal isolado e gratuito, sem apontar para `live`.
- Renomeação do repositório: não realizada. Os rótulos públicos usam NumeriLab desde o PR #31.
- PR #24: aberto. O conteúdo foi superado pela integração, porque a redação revisada do README e o `AGENTS.md` estão na `main`. O encerramento depende de autorização.
- Branches e tags: 21 branches além da `main`, nenhuma `acad/*`, e nenhuma tag publicada. A tag `pre-numerilab` existiu apenas no bundle local.

## Reverter uma publicação

Republique a versão anterior do Hosting (revisão `0b05090`, deploy #13) e proponha um PR de reversão. Não redefina nem force o histórico da `main`.

## Documentação a partir da interface

A documentação mora em `web/docs/`, dentro da pasta que o Firebase publica: fonte única, sem cópias. Os links do rodapé (`Algoritmos`, `Fundamentação`, `Estabilidade`, `Limitações`, `Experimentos`) funcionam tanto localmente quanto na aplicação publicada. Para conferir localmente exatamente o diretório que o Firebase publica, na raiz do clone, sirva só a pasta `web/`:

```bash
python3 -m http.server 8000 --directory web
# navegador em http://localhost:8000/index.html
```

## Calculadora legada (Tkinter)

Os 24 testes de `tests/test_calculadora.py` passaram na v4 com Tkinter real em Python 3.10 e 3.13. A janela abriu em um monitor virtual. A CI usa Python gerenciado com Tcl/Tk e verifica sua disponibilidade antes dos testes.

## Workflow de publicação

O workflow foi atualizado na etapa 10: antes de qualquer deploy ele instala as dependências de validação (incluindo Tkinter), exige a suíte Python completa com as referências científicas obrigatórias, os dois conjuntos de testes JavaScript e a verificação da interface sobre exatamente o diretório publicado. O deploy exige um SHA completo autorizado separadamente no acionamento manual em `main`. O SHA deve ser o do evento e dos checkouts da validação e do deploy. Se a ponta de `main` na hora do acionamento for diferente, o workflow para antes dos testes e da autenticação. O workflow mantém a autenticação keyless por Workload Identity Federation. O último acionamento aprovado foi o #13, em 11/12/2026. Use um canal Firebase isolado e gratuito só depois de confirmar que a identidade WIF permite o canal e que o fluxo não aponta para `live`. Não há URL de prévia. Publicação definitiva de outra revisão, renomeação do repositório e exclusão de branches exigem autorização separada.

# Revisão, publicação e reversão

O bundle inclui as onze etapas cumulativas (0 a 10), a branch local completa `acad/numerilab` e a tag `pre-numerilab` em `3b6cc0604bd22c7d98956ed8b6a7cf847815e582`. A etapa 8 corresponde ao Complemento 02 (novos métodos, apresentação matemática e refinamento visual), a etapa 9 às correções da revisão do Complemento 02 e a etapa 10 às correções da auditoria independente (Complemento 03: convergência, derivação, documentação na hospedagem, workflow e reprodutibilidade). As entregas anteriores (bundles v1, v2 e v3) estão obsoletas e não devem ser usadas. A verificação de 10/12/2026 mostrou a `main` remota nesse SHA e 17 branches antigas, sem branches `acad/*`. Nada foi enviado ou publicado. O PR #24 ficou aberto: a correção do README, a adaptação correspondente dos metadados e o arquivo de orientações foram preservados na entrega local.

## Importar para a auditoria

Não faça push antes da nova auditoria e de autorização separada.

Em uma pasta que contenha o bundle, usando Bash e um Git já autenticado no repositório:

```bash
git clone -b acad/numerilab numerilab-acad-20261210-v4.bundle numerilab-revisao
cd numerilab-revisao
git bundle verify ../numerilab-acad-20261210-v4.bundle
repo=https://github.com/oenzoalmeida/calculadora-python.git
git ls-remote "$repo" refs/heads/main 'refs/heads/acad/*' refs/tags/pre-numerilab
```

## Somente depois da auditoria e da autorização

Pare se `main` divergir do SHA acima ou se as refs `acad/*` ou `pre-numerilab` já existirem. A integração remota começa na base; a branch local já contém a entrega completa. Envie as refs numa operação atômica, sem `--force` e sem enviar `main`:

```bash
etapas=()
for n in 0 1 2 3 4 5 6 7 8 9 10; do
  ref="acad/numerilab-etapa-$n"
  git rev-parse --verify "refs/remotes/origin/$ref" || exit 1
  etapas+=("refs/remotes/origin/$ref:refs/heads/$ref")
done
base=$(git rev-parse 'pre-numerilab^{commit}')
git push --atomic "$repo" \
  refs/tags/pre-numerilab:refs/tags/pre-numerilab \
  "$base:refs/heads/acad/numerilab" \
  "${etapas[@]}"
```

Abra o PR da etapa 0 para `acad/numerilab`, confira os testes e o diff. Integre em sequência preservando os commits, sem squash, e abra a próxima etapa após a anterior. Isso mantém apenas o incremento de cada etapa no PR. Não envie a ponta da integração local à integração remota antes das revisões. Nenhum PR desta fase deve ter `main` como destino.

## Documentação a partir da interface

A documentação mora em `web/docs/`, dentro da pasta que o Firebase publica: fonte única, sem cópias. Os links do rodapé (`Algoritmos`, `Fundamentação`, `Estabilidade`, `Limitações`, `Experimentos`) funcionam tanto localmente quanto na aplicação publicada. Para conferir localmente exatamente o diretório que o Firebase publica, sirva só a pasta `web/` do clone:

```bash
python3 -m http.server 8000 --directory numerilab-revisao/web
# navegador em http://localhost:8000/index.html
```

## Calculadora legada (Tkinter)

Os 24 testes de `tests/test_calculadora.py` passaram na v4 com Tkinter real em Python 3.10 e 3.13. A janela abriu em um monitor virtual. A CI usa Python gerenciado com Tcl/Tk e verifica sua disponibilidade antes dos testes.

## Workflow de publicação

O workflow foi atualizado na etapa 10: antes de qualquer deploy ele instala as dependências de validação (incluindo Tkinter), exige a suíte Python completa com as referências científicas obrigatórias, os dois conjuntos de testes JavaScript e a verificação da interface sobre exatamente o diretório publicado. O deploy exige um SHA completo autorizado separadamente no acionamento manual em `main`. O SHA deve ser o do evento e dos checkouts da validação e do deploy. Se a ponta de `main` na hora do acionamento for diferente, o workflow para antes dos testes e da autenticação. O workflow mantém a autenticação keyless por Workload Identity Federation. O workflow não foi executado nesta entrega. Use um canal Firebase isolado e gratuito só depois de confirmar que a identidade WIF permite o canal e que o fluxo não aponta para `live`. Não há URL de prévia nesta entrega. Publicação definitiva, merge na `main` e renomeação exigem autorização separada. Para reverter uma eventual publicação, republique o conteúdo da tag ou a versão anterior do Hosting e proponha um PR de reversão. Não redefina nem force o histórico de `main`.

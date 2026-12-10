#!/usr/bin/env bash
set -euo pipefail

# Nenhuma consulta a uma referência móvel para decidir o conteúdo publicado.
if [[ ${GITHUB_EVENT_NAME:-} != workflow_dispatch || ${GITHUB_REF:-} != refs/heads/main ]]; then
  echo 'Publicação permitida somente por acionamento manual a partir de main.' >&2
  exit 1
fi
if [[ ! ${SHA_AUTORIZADO:-} =~ ^[0-9a-f]{40}$ || ${SHA_AUTORIZADO:-} != "${GITHUB_SHA:-}" ]]; then
  echo 'Informe o SHA completo autorizado, igual ao SHA do evento.' >&2
  exit 1
fi
if [[ ${1:-} == checkout && $(git rev-parse --verify HEAD) != "$SHA_AUTORIZADO" ]]; then
  echo 'O checkout não corresponde ao SHA autorizado.' >&2
  exit 1
fi

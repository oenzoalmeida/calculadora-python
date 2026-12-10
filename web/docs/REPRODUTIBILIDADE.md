# Reprodutibilidade

O núcleo matemático (`numerilab/` e `web/numerilab/`) e a aplicação web não têm dependências
externas: rodam com a biblioteca padrão de Python 3 e com JavaScript puro no navegador. As
dependências abaixo entram apenas na validação (testes e referências cruzadas) e nos
experimentos medidos.

## Versões efetivamente utilizadas na validação da v4 (10/12/2026)

| Item | Versão |
| --- | --- |
| Python (testes) | 3.10.22 e 3.13.18 |
| Tcl/Tk | 9.0.4 |
| uv | 0.13.8 |
| puppeteer-core / Chrome | 23.11.1 / 157.0.8103.78 |
| Node.js | 22.23.5 |
| NumPy | 2.2.6 |
| SciPy | 1.15.3 |
| mpmath | 1.4.1 |
| Hypothesis | 6.168.5 |

As mesmas versões estão fixadas com `==` em `requirements-dev.txt`, com wheels cp310 e cp313
conferidas para NumPy e SciPy. A CI roda a matriz Python 3.10 e 3.13 (outra versão exige
revisar os pins antes).

## Ambientes testados

- **Validação v4:** Ubuntu 22.04 x86_64, Python 3.10.22 e 3.13.18, Node 22.23.5,
  Chrome headless e Tcl/Tk real; janela legada aberta em monitor virtual.
- **Ambiente da auditoria independente (10/12/2026):** os mesmos 24 testes da calculadora
  legada foram aprovados com Tkinter real, sem simulação; os 62 testes JavaScript e outros
  27 testes Python também foram aprovados. A reprodução integral da suíte Python ficou
  limitada pela ausência da Hypothesis no ambiente da auditoria, o que motivou a fixação
  das versões neste documento.
- **CI (GitHub Actions, ubuntu-latest):** matriz Python 3.10 e 3.13, Node 22, Python gerenciado com Tcl/Tk, referências científicas obrigatórias (`NUMERILAB_EXIGIR_REFERENCIAS=1`),
  suíte JavaScript completa e verificação da interface sobre o diretório publicado.
  O workflow de publicação não foi executado.

## Como reproduzir

```bash
uv venv --managed-python --python 3.13 .venv
uv pip sync --python .venv/bin/python requirements-dev.txt
source .venv/bin/activate
python -c "import tkinter; print(tkinter.Tcl().eval('info patchlevel'))"

# suíte Python completa (NumeriLab + calculadora legada), com referências externas exigidas
NUMERILAB_EXIGIR_REFERENCIAS=1 PYTHONPATH=. python -m unittest discover -s tests -p 'test_*.py'

# suíte JavaScript (calculadora original + espelho NumeriLab)
node --test tests/calculator.test.mjs tests/numerilab.test.mjs

# regenerar a tabela de referência compartilhada (mpmath em 60 dígitos)
python ferramentas/gerar_referencias.py

# experimentos medidos (reescreve web/docs/EXPERIMENTOS.md com o ambiente da execução)
python experimentos/rodar_experimentos.py

# verificação da interface com Google Chrome instalado, sobre o diretório publicado
npm install --no-save puppeteer-core@23.11.1
python3 -m http.server 8765 --directory web &
NUMERILAB_URL=http://127.0.0.1:8765/index.html node ferramentas/testar_interface.mjs
```

A tabela compartilhada `tests/casos-numerilab.json` é lida pelas suítes Python e JavaScript:
qualquer mudança numérica precisa ser espelhada nas duas implementações e a tabela precisa
ser regenerada, para que as duas linguagens não divirjam em silêncio. Os testes de propriedade
da Hypothesis usam sementes fixas, então as execuções são reprodutíveis entre máquinas.

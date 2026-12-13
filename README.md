# Calculadora em Python (e na web) + NumeriLab

Calculadora com interface gráfica desenvolvida em Python utilizando Tkinter. Desde 2026, o repositório também inclui uma versão web construída sobre a mesma lógica, e o **NumeriLab**, um laboratório de métodos numéricos que convive com a calculadora original sem substituí-la.

## Capturas de tela

![Versão web: cálculo com histórico e memória](web/docs/screenshots/calculadora-web.png)

## Contexto

Este foi um dos meus primeiros projetos da faculdade de Ciência da Computação, conservado como parte da evolução do meu portfólio: um utilitário de desktop completo, com tratamento de erros, suporte a teclado e regras de interface, tudo construído com a biblioteca padrão do Python. A versão web foi criada depois, como exercício de adaptação da lógica original ao navegador, sem apagar a versão acadêmica.

## Evolução: original → web

| | Original (Tkinter) | Web |
|---|---|---|
| Interface | Tkinter (desktop) | HTML/CSS/JS puros, responsiva |
| Lógica | `calculadora.py` | `web/calculator.js` (mesma máquina de estados) |
| Histórico | última operação | lista com até 20 cálculos |
| Memória | Não disponível | M+, M−, MR, MC |
| Testes | manuais | 39 testes automatizados (`node --test`) |
| Demo | `python main.py` | https://oenzoa-calculadora.web.app |

A versão web preserva a semântica do original: avaliação encadeada ao trocar operador, divisão por zero como erro explícito, vírgula como separador decimal e o mesmo mapa de teclas.

### Formatação dos resultados

As interfaces mantêm seus formatos próprios, conforme decisão do responsável pelo produto. A versão Python apresenta até dez casas decimais. A versão web usa até doze dígitos significativos. Os zeros finais desnecessários são removidos, e a vírgula é usada como separador decimal. Por exemplo, `1 ÷ 3` aparece como `0,3333333333` no Python e `0,333333333333` na web. Essa diferença de apresentação é intencional e não exige igualdade textual entre as duas interfaces.

## Funcionalidades (web)

- Soma, subtração, multiplicação e divisão.
- Tratamento de divisão por zero e entradas inválidas.
- Porcentagem e alternância de sinal (±).
- Apagar último dígito (⌫) e limpar tudo (C).
- Memória: M+, M−, MR e MC.
- Histórico dos últimos cálculos.
- Suporte a teclado (números, operadores, Enter, Backspace, Esc e %).
- Vírgula como separador decimal.

## NumeriLab: laboratório de métodos numéricos

O NumeriLab adiciona ao projeto um núcleo de métodos numéricos em Python puro (`numerilab/`) com um espelho em JavaScript puro (`web/numerilab/`) e seis módulos na página web: calculadora básica (a original, preservada), calculadora científica, álgebra linear, métodos numéricos, visualização de funções e laboratório comparativo.

- Doze métodos implementados do zero: bisseção, falsa posição (variante Illinois), Newton-Raphson, secante, derivação numérica por diferenças finitas, trapézios, Simpson, interpolação de Lagrange, interpolação de Newton com diferenças divididas, eliminação de Gauss com pivoteamento parcial, Gauss-Jordan (forma escalonada reduzida) e Gauss-Seidel.
- Operações com matrizes e vetores: soma, subtração, multiplicação por escalar, multiplicação de matrizes, transposta, determinante, inversa com diagnósticos, matriz × vetor, produto escalar e norma.
- Apresentação cuidadosa dos resultados: erros, resíduos e motivos de parada em linguagem natural (nenhum identificador interno na tela), zeros mostrados como "0 (na precisão dupla)", distinção entre erro estimado pelo método, resíduo e erro em relação à referência, e resultado antigo marcado como desatualizado quando qualquer parâmetro muda.
- NumPy, SciPy e mpmath aparecem apenas como referência independente nos testes e experimentos, nunca no caminho de cálculo.
- Tratamento explícito de casos patológicos (divisão por zero, derivada nula, matriz singular ou mal condicionada, estagnação, divergência, overflow, limites de iteração), documentado em `web/docs/ESTABILIDADE.md`.
- Documentação completa em `web/docs/`: fundamentação matemática, gramática formal do avaliador, algoritmos e complexidade, arquitetura e decisões, experimentos medidos, limitações e referências.

### Testes do NumeriLab

```bash
# núcleo Python (103 testes, incluindo validação contra mpmath)
pip install -r requirements-dev.txt
PYTHONPATH=. NUMERILAB_EXIGIR_REFERENCIAS=1 python -m unittest discover -s tests -p 'test_numerilab*.py'

# espelho JavaScript (62 testes, incluindo a mesma tabela de referência)

# calculadora legada (24 testes; requer uma instalação Python com Tcl/Tk)
node --test tests/*.test.mjs

# experimentos medidos (gera web/docs/EXPERIMENTOS.md)
python experimentos/rodar_experimentos.py
```

## Tecnologias utilizadas

**Original:** Python 3, Tkinter.

**Web:** HTML, CSS e JavaScript puros (sem frameworks), testes com `node:test`, hospedagem no Firebase Hosting.

## Como executar

### Versão desktop (Python)

```bash
git clone https://github.com/oenzoalmeida/calculadora-python.git
cd calculadora-python
python main.py
```

Na calculadora desktop, abra **NumeriLab** para avaliar expressões e usar os 12 métodos numéricos do núcleo Python. Cada método vem com um exemplo editável e mostra os diagnósticos disponíveis, como convergência, resíduo e erro estimado. Gráficos e laboratório comparativo continuam na versão web.

Para instalar apenas o pacote Python em um ambiente virtual, execute `python -m pip install .` na raiz. O comando `numerilab-desktop` abre o laboratório diretamente. Importar o núcleo em scripts não requer Tkinter; a interface gráfica requer Python com Tcl/Tk e um display.

### Versão web

```bash
# sirva a pasta web/ com qualquer servidor estático, por exemplo:
python -m http.server 8000 --directory web
# abra http://localhost:8000
```

## Estrutura do projeto

```
calculadora-python/
├── calculadora.py          # lógica da versão original (preservada)
├── main.py                 # calculadora Tkinter com acesso ao NumeriLab
├── numerilab/              # núcleo Python e adaptador desktop separado
├── web/                    # versão web
│   ├── index.html          # página única: calculadora + módulos NumeriLab
│   ├── 404.html            # página de erro (Firebase Hosting)
│   ├── robots.txt
│   ├── style.css
│   ├── app.js              # interface da calculadora básica (preservada)
│   ├── calculator.js       # motor de cálculo (adaptação da lógica)
│   ├── numerilab/          # espelho JS do núcleo
│   ├── ui/                 # painéis dos módulos, gráficos, laboratório, Worker
│   └── docs/               # fundamentação, gramática, algoritmos, arquitetura, referências (fonte única, publicada junto)
├── tests/                  # testes Python e JS + tabela mpmath compartilhada
├── experimentos/           # experimentos medidos (gera web/docs/EXPERIMENTOS.md)

├── ferramentas/            # gerador da tabela de referência mpmath
├── firebase.json           # Firebase Hosting
├── .github/workflows/      # CI (Python + web) e deploy
├── pyproject.toml
├── uv.lock
├── README.md
└── .gitignore
```

## Testes

```bash
node --test tests/calculator.test.mjs
```

Cobrem operações básicas, porcentagem, casas decimais, divisão por zero, limpeza, memória e histórico.

## Autor

Enzo Almeida

### Verificação de interface

Sirva `web/` na porta 8765. Para rodar as verificações e gerar capturas, copie `ferramentas/testar_interface.mjs` para uma pasta de testes separada, instale nela `puppeteer-core@23.11.1` e execute `CHROME=/caminho/para/chrome node testar_interface.mjs`. O navegador não faz chamadas a serviços externos para os cálculos. Os testes automatizados de interface não substituem avaliação com leitor de tela e dispositivos reais.

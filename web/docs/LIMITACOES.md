# Limitações e pendências

## Limitações conhecidas

- Precisão dupla em tudo: não há modo de precisão estendida. Acima de ~15 dígitos significativos os
  resultados refletem o piso do IEEE 754, mostrado nos experimentos em vez de escondido.
- O parser aceita uma linguagem própria pequena (GRAMATICA.md); não é compatível com sintaxes de
  CAS (SymPy, Mathematica).
- Newton aceita derivada informada; sem ela, usa diferenças centrais. Não há derivação simbólica
  em nenhum módulo: toda derivada é aproximação por diferenças finitas.
- A falsa posição para por resíduo: perto de raízes múltiplas, |f| pequeno não garante x perto da
  raiz. O Laboratório mostra o erro em relação à referência nesses casos.
- f(x) = 0 em ponto flutuante não prova raiz matemática exata: o subfluxo pode zerar o resíduo
  longe da raiz (regressão: `(x−0.1)·1e-320` para a bisseção a ~1e-4 da raiz com resíduo
  exatamente 0, porque 0,1 decimal não é representável e o produto perde toda a magnitude).
  Nesses casos o motivo é «resíduo nulo em ponto flutuante», o erro estimado não é zerado e o
  encerramento NÃO é convergência demonstrada: `convergiu` vem falso com aviso explicativo. O
  mesmo vale para a precisão esgotada (intervalo ou passo sem movimento em double): motivo
  «estagnacao», sem convergência declarada.
- A derivação numérica rejeita passos não representáveis (x + h = x em double) com diagnóstico
  explícito em vez de devolver um valor enganoso, e sinaliza cancelamento catastrófico no
  numerador; a estimativa de Richardson é a da aproximação refinada devolvida, e fica «sem
  estimativa» quando o refinamento h/2 colapsa na precisão de 64 bits.
- A v4 foi testada com Tkinter real. A abertura da janela também foi verificada em um
  monitor virtual, sem testar manualmente todos os botões e eventos.

## Pendências desta entrega

- Publicação efetiva: branches e PRs no GitHub, canal de preview no Firebase e eventual encerramento do PR #24
  dependem de acesso de escrita ao repositório (token expirado; ver relatório final).
- CI: workflow atualizado localmente; só será validado de fato quando houver push.
- Auditoria do proprietário: merge para main, renomeação do repositório e publicação definitiva
  aguardam autorização expressa, conforme o Complemento 01.

## Relação com Ciência da Computação

O parser aplica linguagens formais, árvores e análise de complexidade. A implementação numérica aplica cálculo, álgebra linear e representação em ponto flutuante. O laboratório usa experimentação reprodutível, e as duas implementações exercitam contratos de software, testes e acessibilidade. Essas relações são temáticas, sem equivalência curricular ou afirmação sobre disciplinas da UNIP.

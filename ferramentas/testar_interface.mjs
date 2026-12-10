import assert from 'node:assert/strict';
import puppeteer from 'puppeteer-core';
const erros = [];
const browser = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', headless: 'new',
  args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const page = await browser.newPage();
page.on('pageerror', (e) => erros.push('pageerror: ' + e.message));
page.on('console', (m) => { if (m.type() === 'error') erros.push('console: ' + m.text()); });
page.on('requestfailed', (r) => erros.push('requestfailed: ' + r.url()));
const sel = (s) => page.waitForSelector(s, { timeout: 8000 });
await page.setViewport({ width: 1280, height: 900 });
await page.goto(process.env.NUMERILAB_URL || 'http://127.0.0.1:8765/index.html', { waitUntil: 'networkidle0' });
await page.screenshot({ path: 'shot-basica-1280.png' });
// calculadora básica preservada
await page.click('[data-valor="7"]'); await page.click('[data-valor="×"]'); await page.click('[data-valor="6"]');
await page.click('[data-acao="igual"]');
const res = await page.$eval('#resultado', (e) => e.textContent);
assert.equal(res.trim(), '42');
console.log('basica 7×6 =', res);
// teclado na básica
await page.keyboard.type('2'); await page.keyboard.press('Enter');
console.log('basica depois do Enter:', await page.$eval('#resultado', (e) => e.textContent));
// científica via aba (teclado: seta)
await page.focus('#aba-basica'); await page.keyboard.press('ArrowRight');
await sel('#cientifica-saida .resultado-grande');
assert.equal(await page.$eval('#aba-cientifica', e => e.getAttribute('aria-selected')), 'true');
assert.equal(await page.$eval('#aba-cientifica', e => document.activeElement === e && e.matches(':focus-visible')), true);
console.log('aba via seta:', await page.$eval('#aba-cientifica', (e) => e.getAttribute('aria-selected')));
console.log('cientifica:', await page.$eval('#cientifica-saida .resultado-grande', (e) => e.textContent.trim()));
await page.evaluate(() => { document.getElementById('cient-expr').value = '-2^2 + 2^3^2'; });
await page.click('#cient-form .botao');
assert.match(await page.$eval('#cientifica-saida .resultado-grande', e => e.textContent), /508/);
console.log('-2^2 + 2^3^2 =', await page.$eval('#cientifica-saida .resultado-grande', (e) => e.textContent.trim()));
await page.screenshot({ path: 'shot-cientifica-1280.png', fullPage: true });
// digitar em campo não deve acionar atalhos da básica
await page.click('#cient-expr'); await page.keyboard.type('3');
console.log('campo recebe dígitos sem atalho:', await page.$eval('#cient-expr', (e) => e.value.slice(-1)));
// edição depois do cálculo marca o resultado como desatualizado
assert.equal(await page.$eval('#cientifica-saida', (e) => e.classList.contains('desatualizado')), true);
assert.match(await page.$eval('#cientifica-saida .aviso-desatualizado', (e) => e.textContent), /Parâmetros alterados/);
assert.equal(await page.$eval('#cientifica-saida .aviso-desatualizado', (e) => getComputedStyle(e).opacity), '1');
console.log('aviso de desatualizado com opacidade plena (legível)');
await page.screenshot({ path: 'shot-cientifica-desatualizado-1280.png' });
await page.click('#cient-form .botao');
assert.equal(await page.$eval('#cientifica-saida', (e) => e.classList.contains('desatualizado')), false);
console.log('marca de desatualizado aparece ao editar e some ao executar');
// álgebra linear
await page.click('#aba-algebra'); await sel('#alg-saida .resultado-grande');
console.log('algebra:', await page.$eval('#alg-saida .resultado-grande', (e) => e.textContent.trim()));
await page.select('#alg-preset', 'hilbert'); await page.click('button.botao.secundario');
await page.waitForFunction(() => document.querySelector('#alg-saida .resultado-grande')?.textContent.includes('determinado'), {timeout:5000});
console.log('hilbert avisos:', await page.$$eval('#alg-saida .aviso', (es) => es.length));
// Gauss-Jordan
await page.select('#alg-metodo', 'gauss-jordan');
await page.click('#painel-algebra button[type=submit]');
await page.waitForFunction(() => document.querySelector('#alg-saida .resultado-grande')?.textContent.includes('Classificação'), { timeout: 5000 });
console.log('gauss-jordan:', await page.$eval('#alg-saida .resultado-grande', (e) => e.textContent.trim()));
// operações com matrizes: de volta ao exemplo "bem" (det = 36), depois determinante e inversa
await page.select('#alg-preset', 'bem'); await page.click('button.botao.secundario');
await page.waitForFunction(() => document.querySelector('#alg-saida .resultado-grande')?.textContent.includes('determinado'), { timeout: 5000 });
await page.select('#alg-metodo', 'matrizes');
await page.select('#alg-op', 'determinante');
await page.click('#painel-algebra button[type=submit]');
await sel('#alg-saida .resultado-grande');
assert.match(await page.$eval('#alg-saida .resultado-grande', (e) => e.textContent), /^det\(A\)36$/);
console.log('det(A):', await page.$eval('#alg-saida .resultado-grande', (e) => e.textContent.trim()));
await page.select('#alg-op', 'inversa');
await page.click('#painel-algebra button[type=submit]');
await page.waitForFunction(() => document.querySelector('#alg-saida')?.textContent.includes('Inversa calculada'), { timeout: 5000 });
assert.match(await page.$eval('#alg-saida', (e) => e.textContent), /Resíduo/);
console.log('inversa exibida com diagnóstico');
await page.select('#alg-op', 'multiplicar');
await page.click('#painel-algebra button[type=submit]');
await page.waitForFunction(() => document.querySelector('#alg-saida')?.textContent.includes('A · B'), { timeout: 5000 });
console.log('multiplicação de matrizes exibida');
// operandos por operação: em A · B só entram A e B (sem escalar, sem coluna laranja)
assert.equal(await page.$eval('#alg-escalar', (e) => e.offsetParent === null), true, 'escalar visível em A·B');
assert.equal(await page.$eval('#alg-grade-b', (e) => e.offsetParent !== null), true, 'matriz B oculta em A·B');
assert.equal(await page.$eval('#alg-grade', (e) => e.classList.contains('sem-vetor')), true);
assert.equal(await page.$eval('#alg-grade .celula.termo', (e) => e.offsetParent === null), true, 'coluna laranja visível em A·B');
assert.equal(await page.$eval('#alg-rotulo-a', (e) => e.textContent), 'Matriz A (fator)');
await page.screenshot({ path: 'shot-algebra-1280.png', fullPage: true });
// escalar: só A e c
await page.select('#alg-op', 'escalar');
assert.equal(await page.$eval('#alg-escalar', (e) => e.offsetParent !== null), true, 'escalar oculto em c·A');
assert.equal(await page.$eval('#alg-grade-b', (e) => e.offsetParent === null), true, 'matriz B visível em c·A');
assert.equal(await page.$eval('#alg-grade .celula.termo', (e) => e.offsetParent === null), true, 'coluna laranja visível em c·A');
// norma: só o vetor v
await page.select('#alg-op', 'norma');
assert.equal(await page.$eval('#alg-grade', (e) => e.classList.contains('so-vetor')), true);
assert.equal(await page.$$eval('#alg-grade .celula', (es) => es.filter((e) => e.offsetParent !== null).length), 3, 'norma mostra só v (3 células no exemplo bem)');
assert.equal(await page.$eval('#alg-rotulo-a', (e) => e.textContent), 'Vetor v');
// matriz-vetor: A com coluna laranja (v), sem B nem escalar
await page.select('#alg-op', 'matriz-vetor');
assert.equal(await page.$eval('#alg-grade .celula.termo', (e) => e.offsetParent !== null), true, 'coluna v oculta em A·v');
assert.equal(await page.$eval('#alg-grade-b', (e) => e.offsetParent === null), true, 'matriz B visível em A·v');
assert.equal(await page.$eval('#alg-escalar', (e) => e.offsetParent === null), true, 'escalar visível em A·v');
console.log('operandos por operação: A·B, c·A, norma e A·v mostram só o que entra na conta');
// volta ao modo A·B para as capturas móveis
await page.select('#alg-op', 'multiplicar');
await page.click('#painel-algebra button[type=submit]');
// métodos
await page.click('#aba-metodos'); await sel('#met-form');
await page.select('#met-metodo', 'newton'); await page.click('#met-form .botao'); await sel('#met-saida .resultado-grande');
console.log('newton:', await page.$eval('#met-saida .resultado-grande', (e) => e.textContent.trim()));
assert.ok(await page.$eval('#met-saida canvas', e => e.getAttribute('aria-label')));
console.log('canvas acessível:', await page.$eval('#met-saida canvas', (e) => e.getAttribute('aria-label')?.slice(0, 60)));
// falsa posição (variante Illinois)
await page.select('#met-metodo', 'falsa-posicao'); await page.click('#met-form .botao'); await sel('#met-saida .resultado-grande');
assert.match(await page.$eval('#met-saida .resultado-grande', (e) => e.textContent), /Raiz aproximada/);
assert.match(await page.$eval('#met-saida', (e) => e.textContent), /resíduo/);
console.log('falsa posição:', await page.$eval('#met-saida .resultado-grande', (e) => e.textContent.trim()));
// derivação numérica
await page.select('#met-metodo', 'derivada'); await page.click('#met-form .botao'); await sel('#met-saida .resultado-grande');
assert.match(await page.$eval('#met-saida .resultado-grande', (e) => e.textContent), /0[.,]540302/);
console.log('derivada:', await page.$eval('#met-saida .resultado-grande', (e) => e.textContent.trim()));
await page.screenshot({ path: 'shot-metodos-1280.png', fullPage: true });
// zero em ponto flutuante não é exatidão: (x-0.1)*1e-320 zera o resíduo longe da raiz
await page.select('#met-metodo', 'bissecao');
await page.evaluate(() => {
  document.getElementById('met-expr').value = '(x-0.1)*1e-320';
  document.getElementById('met-a').value = '-1';
  document.getElementById('met-b').value = '1';
});
await page.click('#met-form .botao'); await sel('#met-saida .resultado-grande');
const textoSubfluxo = await page.$eval('#met-saida', (e) => e.textContent);
assert.match(textoSubfluxo, /NÃO é convergência demonstrada/);
assert.match(textoSubfluxo, /Não é prova de raiz matemática exata/);
assert.ok(!textoSubfluxo.includes('residuo-zero'), 'identificador residuo-zero visível');
assert.match(textoSubfluxo, /Erro estimado \(pelo método\)0[.,]0004/, 'erro estimado deveria ser a meia-largura (~4,9e-4), não zero');
console.log('subfluxo: sem convergência declarada e erro estimado preservado');
await page.screenshot({ path: 'shot-metodos-subfluxo-1280.png', fullPage: true });
// funções
await page.click('#aba-funcoes'); await sel('#fun-saida canvas');
await page.screenshot({ path: 'shot-funcoes-1280.png' });
// laboratório: raízes
await page.click('#aba-laboratorio'); await sel('#lab-form, #lab-saida');
await page.evaluate(() => document.querySelector('#painel-laboratorio .botao').click()); await sel('#lab-saida .tabela');
assert.equal(await page.$$eval('#lab-saida tbody tr', es => es.length) > 3, true);
console.log('lab raízes linhas:', await page.$$eval('#lab-saida tbody tr', (rs) => rs.length));
await page.screenshot({ path: 'shot-lab-1280.png', fullPage: true });
// benchmark com worker
await page.select('#lab-exp', 'bench');
await page.evaluate(() => document.querySelector('#painel-laboratorio .botao').click());
await page.waitForFunction(() => document.querySelector('#lab-saida .tabela'), { timeout: 60000 });
assert.match(await page.$eval('#lab-saida caption', e => e.textContent), /Web Worker/);
console.log('bench via:', await page.$eval('#lab-saida caption', (e) => e.textContent.slice(0, 120)));
// responsividade: os 6 módulos em 390 e 320, com varredura de identificadores internos
const proibidos = ['tolerancia-residuo', 'tolerancia-passo', 'tolerancia-intervalo', 'max-iter', 'residuo-zero-no-extremo', 'residuo-zero', 'raiz-exata', 'raiz-no-extremo',
  'sem-mudanca-de-sinal', 'sem-dominancia-diagonal', 'mal-condicionada', 'singular-numericamente', 'limite-de-iteracoes',
  '(sintaxe)', '(dominio)', '(aplicabilidade)', '(convergencia)', '(parametro)', '(precisao)'];
for (const largura of [390, 320]) {
  await page.setViewport({ width: largura, height: 844 });
  for (const aba of ['basica', 'cientifica', 'algebra', 'metodos', 'funcoes', 'laboratorio']) {
    await page.click('#aba-' + aba);
    await page.waitForFunction(() => true);
    await new Promise((r) => setTimeout(r, 150));
    await page.screenshot({ path: `shot-${aba}-${largura}.png` });
    const texto = await page.evaluate(() => document.body.innerText);
    for (const cod of proibidos) assert.ok(!texto.includes(cod), `identificador interno visível em ${aba}@${largura}: ${cod}`);
  }
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true, `rolagem horizontal em ${largura}`);
}
console.log('6 módulos em 390 e 320 sem rolagem horizontal e sem identificadores internos na tela');
// links de documentação do rodapé resolvem no pacote local (sem depender do GitHub)
const hrefsDocs = await page.$$eval('.rodape a', (as) => as.map((a) => a.getAttribute('href')).filter((h) => h.startsWith('docs/')));
assert.equal(hrefsDocs.length, 5, 'rodapé deveria ter 5 links de documentação');
// os links ficam dentro da raiz publicada pelo Firebase (a pasta web/)
for (const href of hrefsDocs) {
  const alvo = await page.evaluate((h) => new URL(h, location.href).pathname, href);
  assert.ok(alvo.startsWith('/docs/'), `link de documentação sai da pasta publicada: ${href}`);
}
for (const href of hrefsDocs) {
  const st = await page.evaluate(async (h) => (await fetch(new URL(h, location.href))).status, href);
  assert.equal(st, 200, `link de documentação quebrado: ${href}`);
}
console.log('links de documentação resolvem localmente:', hrefsDocs.join(', '));
// foco de teclado visível nos campos da grade de matrizes
await page.click('#aba-algebra'); await sel('#alg-grade .celula');
await page.focus('#alg-grade .celula');
assert.equal(await page.$eval('#alg-grade .celula', (e) => document.activeElement === e), true);
assert.ok(await page.$eval('#alg-grade .celula', (e) => getComputedStyle(e).outlineStyle !== 'none' || getComputedStyle(e).boxShadow !== 'none' || e.matches(':focus-visible')),
  'célula da grade sem indicação de foco');
console.log('grade navegável por teclado com foco indicado');
// contraste das cores principais (WCAG AA para texto normal pede 4,5:1)
const contraste = await page.evaluate(() => {
  const lum = (r, g, b) => { const c = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * c(r) + 0.7152 * c(g) + 0.0722 * c(b); };
  const hex = (h) => h.match(/\w\w/g).map((x) => parseInt(x, 16));
  const pares = [['#14213d', '#f6f4ec'], ['#3b4660', '#f6f4ec'], ['#a8321c', '#f6f4ec'], ['#0b6b63', '#fffdf8'], ['#1d3f8a', '#f6f4ec'], ['#e4e7f0', '#14213d'], ['#7a1f0f', '#fdeee9'], ['#5c4600', '#fff6dc'], ['#fffdf8', '#2c3a60'], ['#ffffff', '#b95a12']];
  return pares.map(([a, b]) => { const [l1, l2] = [lum(...hex(a)), lum(...hex(b))]; return [a, b, ((Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05)).toFixed(2)]; });
});
assert.ok(contraste.every(([, , r]) => Number(r) >= 4.5));
assert.equal(await page.evaluate(() => document.documentElement.scrollWidth === innerWidth), true);
assert.equal(await page.$$eval('[role=tab]', es => es.every(e => e.getBoundingClientRect().right <= innerWidth)), true);
console.log('contraste:', JSON.stringify(contraste));
console.log('ERROS:', erros.length ? erros : 'nenhum');
await browser.close();
assert.deepEqual(erros, []);

/**
 * Gráficos em Canvas 2D, sem bibliotecas. Todo gráfico vem com alternativa textual:
 * o <canvas> recebe role="img" e aria-label com o resumo, e quem chama deve oferecer
 * a tabela dos mesmos dados (ver `alternativaTabular` em quem usa).
 */
import { formatarNumero } from '../numerilab/index.js';

const CORES = ['#0b6b63', '#a8321c', '#2f4a8a', '#7a5a00', '#6b2f7a'];
const TINTA = '#14213d';
const GRADE = '#d8d3c2';

export function tiques(min, max, alvo = 6) {
  if (!Number.isFinite(min) || !Number.isFinite(max) || !(min < max) ||
      !Number.isFinite(alvo) || alvo <= 0) return [];
  const extremos = [min, max];
  const bruto = (max - min) / alvo;
  if (!Number.isFinite(bruto) || bruto <= 0) return extremos;
  const pot = Math.pow(10, Math.floor(Math.log10(bruto)));
  const frac = bruto / pot;
  const passo = (frac < 1.5 ? 1 : frac < 3.5 ? 2 : frac < 7.5 ? 5 : 10) * pot;
  if (!Number.isFinite(passo) || passo <= 0) return extremos;

  const saida = [];
  let v = Math.ceil(min / passo) * passo;
  const limite = max + passo * 1e-9;
  for (let i = 0; i < 64 && Number.isFinite(v) && v <= limite; i += 1) {
    saida.push(Math.abs(v) < passo * 1e-9 ? 0 : v);
    const proximo = v + passo;
    // A soma de um passo pequeno pode ser arredondada de volta ao mesmo ponto.
    if (!(proximo > v)) return extremos;
    v = proximo;
  }
  return saida.length ? saida : extremos;
}

const fmt = (v) => formatarNumero(v, 4);

/**
 * series: [{nome, pontos: [[x,y]|null,...], tipo: 'linha'|'pontos'|'ambos'}]
 * opcoes: {logX, logY, xRot, yRot, titulo, descricao}
 * `null` em pontos interrompe a linha (descontinuidades e valores não finitos).
 */
export function desenhar(canvas, series, opcoes = {}) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const L = canvas.clientWidth || 640;
  const A = canvas.clientHeight || 320;
  canvas.width = Math.round(L * dpr);
  canvas.height = Math.round(A * dpr);
  const g = canvas.getContext('2d');
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, L, A);
  const tx = opcoes.logX ? (v) => Math.log10(v) : (v) => v;
  const ty = opcoes.logY ? (v) => Math.log10(v) : (v) => v;
  const todos = [];
  for (const s of series) for (const p of s.pontos) if (p && Number.isFinite(p[0]) && Number.isFinite(p[1])
    && (!opcoes.logX || p[0] > 0) && (!opcoes.logY || p[1] > 0)) todos.push([tx(p[0]), ty(p[1])]);
  g.font = '12px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
  if (todos.length === 0) {
    g.fillStyle = TINTA; g.fillText('Sem pontos finitos para desenhar.', 16, 28);
    return;
  }
  let [x0, x1] = [Math.min(...todos.map((p) => p[0])), Math.max(...todos.map((p) => p[0]))];
  let [y0, y1] = [Math.min(...todos.map((p) => p[1])), Math.max(...todos.map((p) => p[1]))];
  if (opcoes.xMin !== undefined) x0 = tx(opcoes.xMin);
  if (opcoes.xMax !== undefined) x1 = tx(opcoes.xMax);
  if (opcoes.yMin !== undefined) y0 = ty(opcoes.yMin);
  if (opcoes.yMax !== undefined) y1 = ty(opcoes.yMax);
  if (x0 === x1) { x0 -= 1; x1 += 1; }
  if (y0 === y1) { y0 -= 1; y1 += 1; }
  const folga = (y1 - y0) * 0.06; y0 -= folga; y1 += folga;
  const m = { e: 58, d: 14, c: 14, b: 34 };
  const X = (v) => m.e + ((tx(v) - x0) / (x1 - x0)) * (L - m.e - m.d);
  const Y = (v) => A - m.b - ((ty(v) - y0) / (y1 - y0)) * (A - m.c - m.b);
  g.lineWidth = 1; g.strokeStyle = GRADE; g.fillStyle = TINTA; g.textBaseline = 'middle';
  const rotulo = (v, log) => (log ? '1e' + Math.round(v) : fmt(v));
  for (const v of (opcoes.logY ? tiques(y0, y1, 6).filter(Number.isInteger) : tiques(y0, y1, 6))) {
    const y = A - m.b - ((v - y0) / (y1 - y0)) * (A - m.c - m.b);
    g.beginPath(); g.moveTo(m.e, y); g.lineTo(L - m.d, y); g.stroke();
    g.textAlign = 'right'; g.fillText(rotulo(v, opcoes.logY), m.e - 6, y);
  }
  g.textBaseline = 'top';
  for (const v of (opcoes.logX ? tiques(x0, x1, 6).filter(Number.isInteger) : tiques(x0, x1, 6))) {
    const x = m.e + ((v - x0) / (x1 - x0)) * (L - m.e - m.d);
    g.beginPath(); g.moveTo(x, m.c); g.lineTo(x, A - m.b); g.stroke();
    g.textAlign = 'center'; g.fillText(rotulo(v, opcoes.logX), x, A - m.b + 6);
  }
  // eixos (x = 0 e y = 0, quando visíveis)
  g.strokeStyle = TINTA; g.lineWidth = 1.2;
  if (!opcoes.logY && y0 < 0 && y1 > 0) {
    const y = A - m.b - ((0 - y0) / (y1 - y0)) * (A - m.c - m.b);
    g.beginPath(); g.moveTo(m.e, y); g.lineTo(L - m.d, y); g.stroke();
  }
  if (!opcoes.logX && x0 < 0 && x1 > 0) { const x = m.e + ((0 - x0) / (x1 - x0)) * (L - m.e - m.d); g.beginPath(); g.moveTo(x, m.c); g.lineTo(x, A - m.b); g.stroke(); }
  g.strokeRect(m.e, m.c, L - m.e - m.d, A - m.c - m.b);
  g.save(); g.beginPath(); g.rect(m.e, m.c, L - m.e - m.d, A - m.c - m.b); g.clip();
  series.forEach((s, i) => {
    const cor = s.cor || CORES[i % CORES.length];
    g.strokeStyle = cor; g.fillStyle = cor; g.lineWidth = 2;
    const tipo = s.tipo || 'linha';
    if (tipo !== 'pontos') {
      g.setLineDash(s.tracejado ? [6, 4] : []);
      g.beginPath();
      let aberto = false;
      let lastY = 0;
      for (const p of s.pontos) {
        const ok = p && Number.isFinite(p[0]) && Number.isFinite(p[1]) && (!opcoes.logX || p[0] > 0) && (!opcoes.logY || p[1] > 0);
        if (!ok) { aberto = false; continue; }
        const px = X(p[0]); const py = Y(p[1]);
        if (aberto && Math.abs(py - lastY) > (A - m.c - m.b) * 4) aberto = false; // salto grande: assíntota
        if (aberto) g.lineTo(px, py); else g.moveTo(px, py);
        aberto = true; lastY = py;
      }
      g.stroke(); g.setLineDash([]);
    }
    if (tipo !== 'linha') {
      for (const p of s.pontos) {
        if (p && Number.isFinite(p[0]) && Number.isFinite(p[1]) && (!opcoes.logX || p[0] > 0) && (!opcoes.logY || p[1] > 0)) {
          g.beginPath(); g.arc(X(p[0]), Y(p[1]), 3.5, 0, Math.PI * 2); g.fill();
        }
      }
    }
  });
  g.restore();
  // legenda
  g.textBaseline = 'middle'; g.textAlign = 'left';
  let lx = m.e + 8;
  series.forEach((s, i) => {
    g.fillStyle = s.cor || CORES[i % CORES.length];
    g.fillRect(lx, m.c + 8, 14, 4);
    g.fillStyle = TINTA;
    g.fillText(s.nome, lx + 19, m.c + 10);
    lx += 28 + g.measureText(s.nome).width;
  });
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', (opcoes.titulo ? opcoes.titulo + '. ' : '') + (opcoes.descricao || ''));
}

export { CORES };

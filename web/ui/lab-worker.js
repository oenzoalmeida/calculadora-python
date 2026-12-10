import { executarBench } from './bench.js';

self.onmessage = (ev) => {
  const { repeticoes } = ev.data;
  try {
    const resultados = executarBench(repeticoes, (p) => self.postMessage({ tipo: 'progresso', p }));
    self.postMessage({ tipo: 'fim', resultados });
  } catch (e) {
    self.postMessage({ tipo: 'erro', mensagem: String(e && e.message ? e.message : e) });
  }
};

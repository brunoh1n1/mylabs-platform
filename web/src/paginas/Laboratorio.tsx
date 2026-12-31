import { FitAddon } from '@xterm/addon-fit';
import { Terminal as XTerm } from '@xterm/xterm';
import '@xterm/xterm/css/xterm.css';
import { type ReactNode, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router';
import { api, Falha, type Ganho, type Lab, mensagem } from '../api';
import { Aviso, Icone, Texto, useSessao } from '../comum';
import { type Partes, PedirConta } from './Aula';

function Terminal({ aoCair }: { aoCair: () => void }) {
  const caixa = useRef<HTMLDivElement>(null);
  const cair = useRef(aoCair);
  cair.current = aoCair;
  useEffect(() => {
    const t = new XTerm({
      fontFamily: 'ui-monospace, "Cascadia Code", Menlo, Consolas, monospace', fontSize: 14, cursorBlink: true,
      theme: { background: '#06232E', foreground: '#E3F3F9', cursor: '#1DB9E8', selectionBackground: '#1A5A70', blue: '#6FB7FF', cyan: '#3CC7EE' },
    });
    const ajuste = new FitAddon();
    t.loadAddon(ajuste);
    t.open(caixa.current!);
    ajuste.fit();
    const ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/api/lab/terminal`);
    ws.binaryType = 'arraybuffer';
    let vivo = true;
    const tamanho = () => ws.readyState === 1 && ws.send(JSON.stringify({ linhas: t.rows, colunas: t.cols }));
    const codificar = new TextEncoder();
    ws.onopen = () => { tamanho(); t.focus(); };
    ws.onmessage = (e) => t.write(new Uint8Array(e.data));
    ws.onclose = () => vivo && cair.current();
    t.onData((d) => {
      // Uma colagem grande vai em partes para não passar do limite de cada mensagem.
      const b = codificar.encode(d);
      for (let i = 0; i < b.length && ws.readyState === 1; i += 16384) ws.send(b.slice(i, i + 16384));
    });
    t.onResize(tamanho);
    const olho = new ResizeObserver(() => ajuste.fit());
    olho.observe(caixa.current!);
    return () => { vivo = false; olho.disconnect(); ws.close(); t.dispose(); };
  }, []);
  return <div className="console" ref={caixa} role="region" aria-label="Terminal do laboratório" />;
}

const relogio = (s: number) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;

export function Laboratorio({ curso, aula, destino, ultima, migalha }: Partes & { migalha: ReactNode }) {
  const { eu, atualizar, festejar } = useSessao();
  const [solucoes, setSolucoes] = useState<Record<number, string>>({});
  const [lab, setLab] = useState<Lab | null>();
  const [fim, setFim] = useState(0);
  const [agora, setAgora] = useState(Date.now());
  const [certas, setCertas] = useState<boolean[]>([]);
  const [ocupado, setOcupado] = useState('');
  const [erro, setErro] = useState('');
  const [conexao, setConexao] = useState(0);
  const [caiu, setCaiu] = useState(false);

  const receber = (l: Lab | null) => {
    setLab(l);
    if (l) { setFim(Date.now() + l.restam * 1000); setAgora(Date.now()); }
  };
  useEffect(() => {
    if (eu) api<Lab | null>('/lab').then(receber, (e) => { setLab(null); setErro(mensagem(e)); });
  }, [eu?.nome]);
  useEffect(() => {
    const t = setInterval(() => setAgora(Date.now()), 1000);
    return () => clearInterval(t);
  }, []);

  const aqui = lab?.curso === curso && lab?.aula === aula.slug;
  const restam = Math.max(0, Math.round((fim - agora) / 1000));
  const acabou = aqui && restam === 0;
  const pronto = certas.length > 0 && certas.every(Boolean);

  async function fazer(nome: string, acao: () => Promise<void>) {
    setOcupado(nome); setErro('');
    try { await acao(); } catch (e) {
      setErro(mensagem(e));
      if (e instanceof Falha && e.status === 410) setLab(null);
    }
    setOcupado('');
  }
  const iniciar = () => {
    if (lab && !aqui && !confirm('Você tem outro laboratório aberto. Encerrar aquele e abrir este?')) return;
    if (aqui && !acabou && !confirm('Recomeçar apaga tudo o que você fez neste laboratório. Continuar?')) return;
    return fazer('iniciar', async () => {
      receber(await api<Lab>(`/cursos/${curso}/aulas/${aula.slug}/lab`, 'POST'));
      setCertas([]); setCaiu(false); setConexao((c) => c + 1);
    });
  };
  const verificar = () => fazer('verificar', async () => {
    const r = await api<{ tarefas: boolean[]; concluido: boolean; ganho: Ganho }>('/lab/verificar', 'POST');
    setCertas(r.tarefas);
    festejar(r.ganho);
    if (r.ganho.pontos) await atualizar();
  });
  const mostrar = (i: number) => fazer('solucao', async () => {
    const { solucao } = await api<{ solucao: string }>(`/cursos/${curso}/aulas/${aula.slug}/solucao/${i}`, 'POST');
    setSolucoes((s) => ({ ...s, [i]: solucao }));
  });
  const renovar = () => fazer('renovar', async () => receber(await api<Lab>('/lab/renovar', 'POST')));
  const encerrar = () => fazer('encerrar', async () => { await api('/lab', 'DELETE'); setLab(null); });

  return (
    <div className="lab">
      <section className="roteiro" aria-label="Roteiro">
        {migalha}
        <h1>{aula.titulo}</h1>
        <Texto md={aula.texto} />
        <ol className="tarefas">
          {aula.tarefas.map((t, i) => (
            <li key={t.titulo} className={certas[i] ? 'ok' : certas.length ? 'falta' : ''}>
              <h2>{t.titulo}{certas[i] && <><Icone qual="feito" /><span className="sr">resolvida</span></>}</h2>
              <Texto md={t.enunciado} />
              {certas.length > 0 && !certas[i] && <p className="errado">Ainda não está como pedido.</p>}
              <details><summary>Dica</summary><Texto md={t.dica} /></details>
              {solucoes[i]
                ? <pre className="solucao"><code>{solucoes[i]}</code></pre>
                : eu && <button className="link solucao" onClick={() => mostrar(i)}>{certas[i] ? 'Comparar com a solução' : 'Ver a solução (a tarefa passa a valer 5 pontos)'}</button>}
            </li>
          ))}
        </ol>
        <div role="status">{pronto && <p className="nota">Laboratório concluído.</p>}</div>
        {pronto && <Link className="btn" to={destino}>{ultima ? 'Voltar ao curso' : 'Próxima aula'}</Link>}
      </section>
      <section className="ambiente" aria-label="Ambiente">
        {aqui && !acabou && (
          <div className="controles">
            <button className="btn claro" onClick={verificar} disabled={!!ocupado}>{ocupado === 'verificar' ? 'Verificando…' : 'Verificar tarefas'}</button>
            <span className={restam < 300 ? 'tempo pouco' : 'tempo'}>Restam {relogio(restam)}</span>
            {lab.pode_renovar && <button className="link" onClick={renovar} disabled={!!ocupado}>+30 min</button>}
            <button className="link" onClick={iniciar} disabled={!!ocupado}>{ocupado === 'iniciar' ? 'Recomeçando…' : 'Recomeçar'}</button>
            <button className="link" onClick={encerrar} disabled={!!ocupado}>Encerrar</button>
          </div>
        )}
        <Aviso>{erro}</Aviso>
        {aqui && !acabou && !caiu && <Terminal key={conexao} aoCair={() => setCaiu(true)} />}
        {aqui && !acabou && caiu && (
          <div className="parado">
            <p>A conexão com o terminal caiu. Seu trabalho continua lá.</p>
            <button className="btn claro" onClick={() => { setCaiu(false); setConexao((c) => c + 1); }}>Reconectar</button>
          </div>
        )}
        {(!aqui || acabou) && (
          <div className="parado">
            {acabou && <p>O tempo acabou e o ambiente foi apagado.</p>}
            {!eu ? <PedirConta para="abrir o laboratório" /> : (
              <>
                {!acabou && <p>Você recebe um Linux só seu, que é apagado no fim. Ele não tem acesso à internet.</p>}
                <button className="btn claro" onClick={iniciar} disabled={!!ocupado || lab === undefined}>
                  {ocupado === 'iniciar' ? 'Preparando…' : 'Iniciar laboratório'}
                </button>
              </>
            )}
          </div>
        )}
      </section>
    </div>
  );
}

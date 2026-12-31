import { useRef, useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router';
import { api, type Aula as TAula, type Correcao, type Ganho, mensagem } from '../api';
import { Aviso, Icone, Texto, useBusca, useSessao, useTitulo } from '../comum';
import { Laboratorio } from './Laboratorio';
import { NaoAchei } from './Outras';

export default function Aula() {
  const { curso: cs = '', aula: as = '' } = useParams();
  const { cursos, eu, carregando } = useSessao();
  const { dados, erro } = useBusca<TAula>(`/cursos/${cs}/aulas/${as}`);
  const curso = cursos.find((c) => c.slug === cs);
  useTitulo(dados?.titulo ?? '');
  if (erro) return <NaoAchei />;
  if (!dados || carregando || !curso) return <p className="wrap espera">Carregando…</p>;

  const i = curso.aulas.findIndex((a) => a.slug === as);
  const proxima = curso.aulas[i + 1];
  const destino = proxima ? `/cursos/${cs}/${proxima.slug}` : `/cursos/${cs}`;
  const feita = !!eu?.feitas.includes(`${cs}/${as}`);
  const partes = { curso: cs, aula: dados, destino, ultima: !proxima, feita };
  const migalha = (
    <p className="migalha">
      <Link to={`/cursos/${cs}`}>{curso.titulo}</Link> <span>Aula {i + 1} de {curso.aulas.length}</span>
      {feita && <span className="feita"><Icone qual="feito" />Concluída</span>}
    </p>
  );
  if (dados.tipo === 'lab') return <Laboratorio key={as} {...partes} migalha={migalha} />;
  return (
    <div className="wrap secao estreita">
      {migalha}
      <h1>{dados.titulo}</h1>
      {dados.tipo === 'quiz' ? <Quiz key={as} {...partes} /> : <Leitura key={as} {...partes} />}
    </div>
  );
}

export interface Partes { curso: string; aula: TAula; destino: string; ultima: boolean; feita: boolean }

export function PedirConta({ para }: { para: string }) {
  const { pathname } = useLocation();
  return <p className="pedir"><Link className="btn" to="/entrar" state={{ volta: pathname }}>Entrar para {para}</Link></p>;
}

function Leitura({ curso, aula, destino, ultima, feita }: Partes) {
  const { eu, atualizar, festejar } = useSessao();
  const navegar = useNavigate();
  const [erro, setErro] = useState('');
  async function concluir() {
    try {
      if (eu && !feita) {
        festejar(await api<Ganho>(`/cursos/${curso}/aulas/${aula.slug}/concluir`, 'POST'));
        await atualizar();
      }
      navegar(destino);
    } catch (e) { setErro(mensagem(e)); }
  }
  return (
    <>
      {aula.tipo === 'video' ? <Video curso={curso} aula={aula} /> : <Texto md={aula.texto} />}
      <Aviso>{erro}</Aviso>
      <div className="acoes">
        <button className="btn" onClick={concluir}>{ultima ? 'Concluir' : eu && !feita ? 'Concluir e avançar' : 'Próxima aula'}</button>
      </div>
    </>
  );
}

function Video({ curso, aula }: { curso: string; aula: TAula }) {
  const base = `/videos/${curso}/${aula.slug}`;
  const video = useRef<HTMLVideoElement>(null);
  const [falhou, setFalhou] = useState(false);
  return (
    <>
      {falhou ? <p className="aviso">O vídeo não carregou. O texto completo está logo abaixo.</p> : (
        <video ref={video} controls preload="metadata" playsInline poster={`${base}.jpg`} onError={() => setFalhou(true)} src={`${base}.mp4`}>
          <track kind="captions" src={`${base}.vtt`} srcLang="pt-BR" label="Português" default />
        </video>
      )}
      {!falhou && (
        <p className="velocidade">Velocidade: {[1, 1.25, 1.5, 2].map((v) => (
          <button key={v} className="link" onClick={() => { if (video.current) video.current.playbackRate = v; }}>{v.toLocaleString('pt-BR')}x</button>
        ))}</p>
      )}
      <details className="transcricao" open={falhou}>
        <summary>Ler a transcrição</summary>
        {aula.transcricao.map((t) => <p key={t}>{t}</p>)}
      </details>
    </>
  );
}

function Quiz({ curso, aula, destino, ultima }: Partes) {
  const { eu, atualizar, festejar } = useSessao();
  const [respostas, setRespostas] = useState<(number | undefined)[]>(aula.perguntas.map(() => undefined));
  const [nota, setNota] = useState<Correcao>();
  const [erro, setErro] = useState('');
  async function corrigir() {
    setErro('');
    try {
      const r = await api<Correcao>(`/cursos/${curso}/aulas/${aula.slug}/quiz`, 'POST', { respostas });
      setNota(r);
      if (r.aprovado) { festejar(r.ganho); await atualizar(); }
    } catch (e) { setErro(mensagem(e)); }
  }
  return (
    <>
      {aula.perguntas.map((p, i) => {
        const c = nota?.correcao[i];
        return (
          <fieldset key={p.pergunta} className="pergunta" disabled={!!nota}>
            <legend><Texto linha md={`${i + 1}. ${p.pergunta}`} /></legend>
            {p.opcoes.map((o, j) => (
              <label key={o}>
                <input type="radio" name={`p${i}`} checked={respostas[i] === j} onChange={() => setRespostas(respostas.with(i, j))} />
                <Texto linha md={o} />
              </label>
            ))}
            {c && <p className={c.acertou ? 'certo' : 'errado'}><b>{c.acertou ? 'Certa.' : 'Errada.'}</b> {c.explicacao && <Texto linha md={c.explicacao} />}</p>}
          </fieldset>
        );
      })}
      <div role="status">
        {nota && <p className="nota">Você acertou {nota.acertos} de {nota.total}. {nota.aprovado ? 'Quiz concluído.' : 'São necessários 70% de acertos.'}</p>}
      </div>
      <Aviso>{erro}</Aviso>
      {!eu ? <PedirConta para="responder" /> : (
        <div className="acoes">
          {!nota && <button className="btn" disabled={respostas.includes(undefined)} onClick={corrigir}>Corrigir</button>}
          {nota && !nota.aprovado && <button className="btn" onClick={() => setNota(undefined)}>Tentar de novo</button>}
          {nota?.aprovado && <Link className="btn" to={destino}>{ultima ? 'Voltar ao curso' : 'Próxima aula'}</Link>}
        </div>
      )}
    </>
  );
}

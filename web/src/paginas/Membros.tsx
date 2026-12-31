import { type FormEvent, useState } from 'react';
import { Link, Navigate, useNavigate, useParams, useSearchParams } from 'react-router';
import { api, type Config, type Membro, mensagem } from '../api';
import { Aviso, Barra, contar, Icone, Nivel, useBusca, useSessao, useTitulo } from '../comum';
import { irParaRede } from './Entrar';
import { NaoAchei } from './Outras';

const PERIODOS = { semana: 'Esta semana', mes: 'Este mês', geral: 'Desde o início' };

export function Ranking() {
  const [periodo, setPeriodo] = useState<keyof typeof PERIODOS>('semana');
  const { eu } = useSessao();
  const { dados, erro } = useBusca<{ nome: string; pontos: number; nivel: string }[]>(`/ranking/${periodo}`);
  useTitulo('Ranking');
  return (
    <div className="wrap secao estreita">
      <div className="cab"><h1>Ranking</h1><p>Aulas, laboratórios e quizzes valem pontos. Refazer não soma de novo.</p></div>
      <div className="filtros" role="group" aria-label="Período">
        {Object.entries(PERIODOS).map(([k, nome]) => (
          <button key={k} aria-pressed={periodo === k} onClick={() => setPeriodo(k as keyof typeof PERIODOS)}>{nome}</button>
        ))}
      </div>
      <Aviso>{erro}</Aviso>
      {dados?.length === 0 && <p>Ninguém pontuou neste período ainda. <Link to="/">Comece agora</Link>.</p>}
      {!!dados?.length && (
        <div className="rolar"><table className="ranking">
          <thead><tr><th>Posição</th><th>Membro</th><th>Nível</th><th>Pontos</th></tr></thead>
          <tbody>{dados.map((m, i) => (
            <tr key={m.nome} className={m.nome === eu?.nome ? 'meu' : ''}>
              <td>{i + 1}º</td><td><Link to={`/membros/${m.nome}`}>{m.nome}</Link></td><td>{m.nivel}</td><td>{m.pontos.toLocaleString('pt-BR')}</td>
            </tr>
          ))}</tbody>
        </table></div>
      )}
    </div>
  );
}

const iso = (d: Date) => d.toLocaleDateString('sv-SE', { timeZone: 'America/Fortaleza' });

function Atividade({ dias }: { dias: Record<string, number> }) {
  const quadros = Array.from({ length: 84 }, (_, i) => iso(new Date(Date.now() - (83 - i) * 864e5)));
  const ativos = Object.keys(dias).length;
  return (
    <figure className="atividade">
      <div aria-hidden="true">
        {quadros.map((d) => {
          const n = dias[d] ?? 0;
          return <i key={d} className={`q${n === 0 ? 0 : n < 50 ? 1 : n < 150 ? 2 : 3}`} title={`${d.split('-').reverse().join('/')}: ${n} pontos`} />;
        })}
      </div>
      <figcaption>{ativos} {ativos === 1 ? 'dia' : 'dias'} de estudo nas últimas 12 semanas</figcaption>
    </figure>
  );
}

export function Perfil() {
  const { nome = '' } = useParams();
  const { eu } = useSessao();
  const { dados, erro } = useBusca<Membro>(`/membros/${encodeURIComponent(nome)}`);
  useTitulo(nome);
  if (erro) return <NaoAchei />;
  if (!dados) return <p className="wrap espera">Carregando…</p>;
  const ganhas = dados.medalhas.filter((m) => m.quando).length;
  return (
    <div className="wrap secao estreita">
      <h1>{dados.nome}</h1>
      <p className="meta">Membro desde {dados.desde.split('-').reverse().join('/')}</p>
      <Nivel jogo={dados} />
      <p className="fogo"><Icone qual="fogo" /> {dados.sequencia} {dados.sequencia === 1 ? 'dia seguido' : 'dias seguidos'} de estudo</p>
      {eu?.nome === dados.nome && <div className="acoes"><Link className="btn vazio" to="/conta">Conta e preferências</Link></div>}
      <h2>Atividade</h2>
      <Atividade dias={dados.atividade} />
      <h2>Medalhas: {ganhas} de {dados.medalhas.length}</h2>
      <ul className="medalhas">
        {dados.medalhas.map((m) => (
          <li key={m.chave} className={m.quando ? 'ganha' : ''}>
            <Icone qual="medalha" />
            <div><b>{m.nome}</b><p>{m.descricao}{!m.quando && <span className="sr"> (ainda não conquistada)</span>}</p></div>
          </li>
        ))}
      </ul>
      {dados.cursos.length > 0 && <><h2>Cursos concluídos</h2><ul className="lista">{dados.cursos.map((c) => <li key={c}>{c}</li>)}</ul></>}
    </div>
  );
}

const AVISOS: Record<string, string> = {
  ligada: 'Rede conectada. Agora você pode entrar por ela.',
  ocupada: 'Essa conta da rede social já está ligada a outro membro.',
};

export function Conta() {
  const { eu, cursos, carregando, atualizar } = useSessao();
  const navegar = useNavigate();
  const [busca] = useSearchParams();
  const config = useBusca<Config>('/config').dados;
  const [aviso, setAviso] = useState(AVISOS[busca.has('ligada') ? 'ligada' : busca.get('falha') ?? ''] ?? '');
  useTitulo('Sua conta');
  if (carregando) return <p className="wrap espera">Carregando…</p>;
  if (!eu) return <Navigate to="/entrar" state={{ volta: '/conta' }} replace />;
  const meus = cursos.filter((c) => contar(eu, c) > 0);

  async function tentar(acao: () => Promise<unknown>, certo: string) {
    try { await acao(); await atualizar(); setAviso(certo); } catch (x) { setAviso(mensagem(x)); }
  }
  function salvar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    return tentar(() => api('/eu', 'PATCH', { nome: f.get('nome'), visivel: f.get('visivel') === 'on' }), 'Perfil salvo.');
  }
  function trocar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = e.currentTarget;
    return tentar(async () => { await api('/senha', 'POST', Object.fromEntries(new FormData(f))); f.reset(); },
      'Senha salva. Os outros aparelhos foram desconectados.');
  }
  async function apagar() {
    if (!confirm('Apagar a conta, o progresso e os certificados? Não dá para desfazer.')) return;
    try { await api('/eu', 'DELETE'); await atualizar(); navegar('/'); } catch (x) { setAviso(mensagem(x)); }
  }
  return (
    <div className="wrap secao estreita">
      <h1>Sua conta</h1>
      {busca.has('nova') && <p className="sub">Boas-vindas! Escolha como quer aparecer no certificado e no ranking.</p>}
      <div role="status">{aviso && <p className="recado">{aviso}</p>}</div>
      <form className="formulario" onSubmit={salvar} key={`${eu.nome}${eu.visivel}`}>
        <label>Nome de usuário<input name="nome" type="text" defaultValue={eu.nome} required minLength={3} maxLength={30} autoComplete="username" spellCheck={false} /></label>
        <label className="marcar"><input name="visivel" type="checkbox" defaultChecked={eu.visivel} />Aparecer no ranking e ter perfil público</label>
        <button className="btn">Salvar perfil</button>
      </form>
      <h2>Seu progresso</h2>
      {!meus.length && <p>Você ainda não concluiu nenhuma aula. <Link to="/">Escolha um curso</Link>.</p>}
      <ul className="lista">
        {meus.map((c) => (
          <li key={c.slug}>
            <Link to={`/cursos/${c.slug}`}>{c.titulo}</Link>
            <Barra feitas={contar(eu, c)} total={c.aulas.length} />
            {eu.certificados[c.slug] && <Link to={`/certificado/${eu.certificados[c.slug]}`}>Certificado</Link>}
          </li>
        ))}
      </ul>
      {!!config?.redes.length && (
        <>
          <h2>Entrar com redes sociais</h2>
          <ul className="lista">
            {config.redes.map((r) => (
              <li key={r.chave} className="rede">{r.nome}
                {eu.redes.includes(r.chave)
                  ? <button className="link" onClick={() => tentar(() => api(`/redes/${r.chave}`, 'DELETE'), 'Rede desconectada.')}>Desconectar</button>
                  : <button className="link" onClick={() => tentar(() => irParaRede(r.chave), '')}>Conectar</button>}
              </li>
            ))}
          </ul>
        </>
      )}
      <h2>{eu.tem_senha ? 'Trocar a senha' : 'Criar uma senha'}</h2>
      <form className="formulario" onSubmit={trocar}>
        {eu.tem_senha && <label>Senha atual<input name="atual" type="password" required autoComplete="current-password" /></label>}
        <label>Nova senha<input name="nova" type="password" required minLength={10} autoComplete="new-password" /></label>
        <button className="btn">Salvar senha</button>
      </form>
      <h2>Apagar a conta</h2>
      <p>Guardamos só o nome de usuário, a senha embaralhada, o progresso e, se você usar uma rede social, o número da sua conta nela. Tudo é apagado na hora.</p>
      <button className="btn perigo" onClick={apagar}>Apagar minha conta</button>
    </div>
  );
}

import { type FormEvent, useState } from 'react';
import { Link, Navigate, useNavigate, useParams } from 'react-router';
import { api, type Certificado as Cert, mensagem, type Painel } from '../api';
import { Aviso, Barra, contar, duracao, useBusca, useSessao, useTitulo } from '../comum';

export function NaoAchei() {
  useTitulo('Página não encontrada');
  return (
    <div className="wrap secao formulario">
      <h1>Página não encontrada</h1>
      <p>O endereço pode ter mudado.</p>
      <Link className="btn" to="/">Ver os cursos</Link>
    </div>
  );
}

export function Conta() {
  const { eu, cursos, carregando, atualizar } = useSessao();
  const navegar = useNavigate();
  const [aviso, setAviso] = useState('');
  useTitulo('Sua conta');
  if (carregando) return <p className="wrap espera">Carregando…</p>;
  if (!eu) return <Navigate to="/entrar" state={{ volta: '/conta' }} replace />;
  const meus = cursos.filter((c) => contar(eu, c) > 0);

  async function trocar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = e.currentTarget;
    try {
      await api('/senha', 'POST', Object.fromEntries(new FormData(f)));
      f.reset();
      setAviso('Senha alterada. Os outros aparelhos foram desconectados.');
    } catch (x) { setAviso(mensagem(x)); }
  }
  async function apagar() {
    if (!confirm('Apagar a conta, o progresso e os certificados? Não dá para desfazer.')) return;
    try {
      await api('/eu', 'DELETE');
      await atualizar();
      navegar('/');
    } catch (x) { setAviso(mensagem(x)); }
  }
  return (
    <div className="wrap secao estreita">
      <h1>{eu.nome}</h1>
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
      <h2>Trocar a senha</h2>
      <form className="formulario" onSubmit={trocar}>
        <label>Senha atual<input name="atual" type="password" required autoComplete="current-password" /></label>
        <label>Nova senha<input name="nova" type="password" required minLength={10} autoComplete="new-password" /></label>
        <Aviso>{aviso}</Aviso>
        <button className="btn">Trocar a senha</button>
      </form>
      <h2>Apagar a conta</h2>
      <p>Guardamos só o seu nome de usuário, a senha embaralhada e o progresso. Tudo é apagado na hora.</p>
      <button className="btn perigo" onClick={apagar}>Apagar minha conta</button>
    </div>
  );
}

export function Certificado() {
  const { codigo } = useParams();
  const { dados, erro } = useBusca<Cert>(`/certificados/${encodeURIComponent(codigo ?? '')}`);
  useTitulo('Certificado');
  if (erro) return <div className="wrap secao formulario"><h1>Certificado não encontrado</h1><p>Confira se o código está completo.</p></div>;
  if (!dados) return <p className="wrap espera">Carregando…</p>;
  const quando = dados.quando.split('-').reverse().join('/');
  return (
    <div className="wrap secao">
      <article className="certificado">
        <img src="/logo.png" alt="MyLabs" />
        <h1>Certificado de conclusão</h1>
        <p className="nome">{dados.nome}</p>
        <p>concluiu todas as aulas e laboratórios do curso</p>
        <p className="titulo">{dados.curso}</p>
        <p>{dados.minutos && <>Carga estimada de {duracao(dados.minutos)}. </>}Emitido em {quando}.</p>
        <p className="codigo">Confira em {location.host}/certificado/{dados.codigo}</p>
      </article>
      <button className="btn imprimir" onClick={() => print()}>Imprimir ou salvar em PDF</button>
    </div>
  );
}

export function Admin() {
  const { dados, erro } = useBusca<Painel>('/admin');
  const { cursos } = useSessao();
  useTitulo('Painel');
  if (erro) return <NaoAchei />;
  if (!dados) return <p className="wrap espera">Carregando…</p>;
  const titulo = (s: string) => cursos.find((c) => c.slug === s)?.titulo ?? s;
  return (
    <div className="wrap secao">
      <h1>Painel</h1>
      <dl className="numeros">
        <div><dt>Alunos</dt><dd>{dados.usuarios}</dd></div>
        <div><dt>Certificados</dt><dd>{dados.certificados}</dd></div>
        <div><dt>Labs abertos</dt><dd>{dados.executor ? `${dados.executor.sessoes} de ${dados.executor.maximo}` : 'fora do ar'}</dd></div>
      </dl>
      <h2>Cursos</h2>
      <div className="rolar"><table>
        <thead><tr><th>Curso</th><th>Alunos</th><th>Aulas concluídas</th></tr></thead>
        <tbody>{dados.cursos.map((c) => <tr key={c.curso}><td>{titulo(c.curso)}</td><td>{c.alunos}</td><td>{c.aulas}</td></tr>)}</tbody>
      </table></div>
      <h2>Alunos mais recentes</h2>
      <div className="rolar"><table>
        <thead><tr><th>Usuário</th><th>Criado (UTC)</th><th>Aulas concluídas</th></tr></thead>
        <tbody>{dados.recentes.map((r) => <tr key={r.nome}><td>{r.nome}</td><td>{r.criado}</td><td>{r.aulas}</td></tr>)}</tbody>
      </table></div>
    </div>
  );
}

import { Link, useParams } from 'react-router';
import type { Certificado as Cert, Painel } from '../api';
import { duracao, useBusca, useSessao, useTitulo } from '../comum';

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
        <img className="escuro" src="/logo-escuro.png" alt="MyLabs" />
        <img className="claro-impresso" src="/logo.png" alt="" />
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

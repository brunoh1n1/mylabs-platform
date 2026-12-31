import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router';
import { api, mensagem } from '../api';
import { Aviso, Barra, contar, duracao, Icone, TIPOS, useSessao, useTitulo } from '../comum';
import { NaoAchei } from './Outras';

export function Inicio() {
  const { cursos, eu, carregando, falha } = useSessao();
  const [area, setArea] = useState('');
  useTitulo('Laboratórios práticos de tecnologia');
  const areas = [...new Set(cursos.map((c) => c.area))];
  const labs = cursos.reduce((n, c) => n + c.labs, 0);
  return (
    <>
      <section className="hero">
        <div className="wrap">
          <div>
            <h1>Aprenda fazendo, num terminal de verdade</h1>
            <p>Leia o essencial, abra o laboratório no navegador e receba a correção de cada tarefa na hora. Sem instalar nada.</p>
            {cursos.length > 0 && (
              <Link className="btn claro" to={`/cursos/${cursos[0].slug}`}>Começar por {cursos[0].titulo}</Link>
            )}
          </div>
          <pre className="amostra" aria-hidden="true"><i>aluno@lab</i>:~$ chmod 600 app/chave.pem{'\n'}<i>aluno@lab</i>:~$ ls -l app/chave.pem{'\n'}-rw------- 1 aluno aluno 70 chave.pem{'\n\n'}<b>✓ Proteja a chave</b></pre>
        </div>
      </section>
      <section className="wrap secao">
        <div className="cab">
          <h2>Cursos</h2>
          {labs > 0 && <p>{cursos.length} cursos e {labs} laboratórios, todos gratuitos e de código aberto.</p>}
        </div>
        <Aviso>{falha}</Aviso>
        {carregando && <p className="espera">Carregando…</p>}
        {areas.length > 1 && (
          <div className="filtros" role="group" aria-label="Filtrar por área">
            {['', ...areas].map((a) => (
              <button key={a} aria-pressed={area === a} onClick={() => setArea(a)}>{a || 'Todas'}</button>
            ))}
          </div>
        )}
        <ul className="cursos">
          {cursos.filter((c) => !area || c.area === area).map((c) => (
            <li key={c.slug}>
              <p className="area">{c.area}</p>
              <h3><Link to={`/cursos/${c.slug}`}>{c.titulo}</Link></h3>
              <p>{c.resumo}</p>
              <p className="meta">Nível {c.nivel}, {c.labs} {c.labs === 1 ? 'laboratório' : 'laboratórios'}, {duracao(c.minutos)}</p>
              {eu && contar(eu, c) > 0 && <Barra feitas={contar(eu, c)} total={c.aulas.length} />}
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}

export function VerCurso() {
  const { curso: slug } = useParams();
  const { cursos, eu, carregando, atualizar } = useSessao();
  const navegar = useNavigate();
  const [erro, setErro] = useState('');
  const curso = cursos.find((c) => c.slug === slug);
  useTitulo(curso?.titulo ?? '');
  if (carregando) return <p className="wrap espera">Carregando…</p>;
  if (!curso) return <NaoAchei />;

  const feita = (a: string) => !!eu?.feitas.includes(`${curso.slug}/${a}`);
  const feitas = contar(eu, curso);
  const proxima = curso.aulas.find((a) => !feita(a.slug));
  const certificado = eu?.certificados[curso.slug];
  async function emitir() {
    try {
      const { codigo } = await api<{ codigo: string }>(`/cursos/${curso!.slug}/certificado`, 'POST');
      await atualizar();
      navegar(`/certificado/${codigo}`);
    } catch (e) { setErro(mensagem(e)); }
  }
  return (
    <div className="wrap secao estreita">
      <p className="area">{curso.area}</p>
      <h1>{curso.titulo}</h1>
      <p className="sub">{curso.resumo}</p>
      <p className="meta">Nível {curso.nivel}, {duracao(curso.minutos)}</p>
      {eu && <Barra feitas={feitas} total={curso.aulas.length} />}
      <div className="acoes">
        {proxima && <Link className="btn" to={`/cursos/${curso.slug}/${proxima.slug}`}>{feitas ? 'Continuar' : 'Começar'}</Link>}
        {certificado && <Link className="btn" to={`/certificado/${certificado}`}>Ver certificado</Link>}
        {eu && !proxima && !certificado && <button className="btn" onClick={emitir}>Emitir certificado</button>}
      </div>
      <Aviso>{erro}</Aviso>
      <ol className="aulas">
        {curso.aulas.map((a) => (
          <li key={a.slug}>
            <Link to={`/cursos/${curso.slug}/${a.slug}`}>
              <Icone qual={feita(a.slug) ? 'feito' : a.tipo} />
              <span>{a.titulo}{feita(a.slug) && <span className="sr"> (concluída)</span>}</span>
              <small>{TIPOS[a.tipo]}, {a.minutos} min</small>
            </Link>
          </li>
        ))}
      </ol>
    </div>
  );
}

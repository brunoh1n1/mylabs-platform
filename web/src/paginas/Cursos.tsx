import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router';
import { api, mensagem } from '../api';
import { Aviso, Barra, contar, duracao, Icone, Nivel, TIPOS, useSessao, useTitulo } from '../comum';
import { NaoAchei } from './Outras';

export function Inicio() {
  const { cursos, trilhas, eu, carregando, falha } = useSessao();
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
      {eu && <section className="wrap resumo" aria-label="Seu progresso"><Nivel jogo={eu.jogo} /></section>}
      {trilhas.length > 0 && (
        <section className="wrap secao curta">
          <div className="cab">
            <h2>Trilhas</h2>
            <p>Uma ordem de estudo do começo ao objetivo, para você não precisar escolher o próximo passo.</p>
          </div>
          <ListaTrilhas />
        </section>
      )}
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
              <p className="meta">Nível {c.nivel}, {c.modulos.length} {c.modulos.length === 1 ? 'módulo' : 'módulos'}, {c.labs} {c.labs === 1 ? 'laboratório' : 'laboratórios'}, {duracao(c.minutos)}</p>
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
      <p className="meta">Nível {curso.nivel}, {curso.modulos.length} módulos, {curso.labs} laboratórios, {duracao(curso.minutos)}, {curso.pontos.toLocaleString('pt-BR')} pontos</p>
      {eu && <Barra feitas={feitas} total={curso.aulas.length} />}
      <div className="acoes">
        {proxima && <Link className="btn" to={`/cursos/${curso.slug}/${proxima.slug}`}>{feitas ? 'Continuar' : 'Começar'}</Link>}
        {certificado && <Link className="btn" to={`/certificado/${certificado}`}>Ver certificado</Link>}
        {eu && !proxima && !certificado && <button className="btn" onClick={emitir}>Emitir certificado</button>}
      </div>
      <Aviso>{erro}</Aviso>
      {curso.modulos.map((m, i) => {
        const aulas = curso.aulas.filter((a) => a.modulo === m.slug);
        const prontas = aulas.filter((a) => feita(a.slug)).length;
        return (
          <details key={m.slug} className="modulo" open={proxima ? proxima.modulo === m.slug : i === 0}>
            <summary>
              <h2>{i + 1}. {m.titulo}</h2>
              <small>{eu && `${prontas} de ${aulas.length} aulas, `}{duracao(aulas.reduce((n, a) => n + a.minutos, 0))}</small>
            </summary>
            {m.resumo && <p>{m.resumo}</p>}
            <ol className="aulas">
              {aulas.map((a) => (
                <li key={a.slug}>
                  <Link to={`/cursos/${curso.slug}/${a.slug}`}>
                    <Icone qual={feita(a.slug) ? 'feito' : a.tipo} />
                    <span>{a.titulo}{feita(a.slug) && <span className="sr"> (concluída)</span>}</span>
                    <small>{TIPOS[a.tipo]}, {a.minutos} min, {a.pontos} pts</small>
                  </Link>
                </li>
              ))}
            </ol>
          </details>
        );
      })}
    </div>
  );
}

function useTrilha() {
  const { cursos, eu } = useSessao();
  return (slugs: string[]) => {
    const lista = slugs.map((s) => cursos.find((c) => c.slug === s)).filter((c) => !!c);
    return {
      lista,
      total: lista.reduce((n, c) => n + c.aulas.length, 0),
      feitas: lista.reduce((n, c) => n + contar(eu, c), 0),
      minutos: lista.reduce((n, c) => n + c.minutos, 0),
    };
  };
}

function ListaTrilhas() {
  const { trilhas, eu } = useSessao();
  const medir = useTrilha();
  return (
    <ul className="cursos">
      {trilhas.map((t) => {
        const m = medir(t.cursos);
        return (
          <li key={t.slug}>
            <h3><Link to={`/trilhas/${t.slug}`}>{t.titulo}</Link></h3>
            <p>{t.resumo}</p>
            <p className="meta">{t.cursos.length} cursos, {duracao(m.minutos)}</p>
            {eu && m.feitas > 0 && <Barra feitas={m.feitas} total={m.total} />}
          </li>
        );
      })}
    </ul>
  );
}

export function Trilhas() {
  useTitulo('Trilhas');
  return (
    <div className="wrap secao">
      <div className="cab"><h1>Trilhas</h1><p>Escolha um objetivo e siga os cursos na ordem.</p></div>
      <ListaTrilhas />
    </div>
  );
}

export function VerTrilha() {
  const { trilha: slug } = useParams();
  const { trilhas, eu, carregando } = useSessao();
  const medir = useTrilha();
  const t = trilhas.find((x) => x.slug === slug);
  useTitulo(t?.titulo ?? '');
  if (carregando) return <p className="wrap espera">Carregando…</p>;
  if (!t) return <NaoAchei />;
  const m = medir(t.cursos);
  const proximo = m.lista.find((c) => contar(eu, c) < c.aulas.length);
  return (
    <div className="wrap secao estreita">
      <p className="area">Trilha</p>
      <h1>{t.titulo}</h1>
      <p className="sub">{t.resumo}</p>
      <p><b>Ao terminar, você consegue:</b> {t.objetivo}</p>
      <p className="meta">{m.lista.length} cursos, {duracao(m.minutos)}, bônus de 500 pontos no fim</p>
      {eu && <Barra feitas={m.feitas} total={m.total} />}
      <div className="acoes">
        {proximo
          ? <Link className="btn" to={`/cursos/${proximo.slug}`}>{m.feitas ? 'Continuar' : 'Começar'}: {proximo.titulo}</Link>
          : <p className="nota">Trilha concluída.</p>}
      </div>
      <ol className="etapas">
        {m.lista.map((c) => {
          const n = contar(eu, c);
          return (
            <li key={c.slug} className={n === c.aulas.length ? 'pronta' : ''}>
              <h2><Link to={`/cursos/${c.slug}`}>{c.titulo}</Link></h2>
              <p>{c.resumo}</p>
              <p className="meta">{c.modulos.length} módulos, {duracao(c.minutos)}</p>
              {eu && n > 0 && <Barra feitas={n} total={c.aulas.length} />}
            </li>
          );
        })}
      </ol>
    </div>
  );
}

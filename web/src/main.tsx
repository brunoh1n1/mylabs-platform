import { lazy, StrictMode, Suspense, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter, Link, NavLink, Route, Routes, useLocation, useNavigate } from 'react-router';
import { api, type Curso, type Eu, Falha, type Ganho, mensagem, type Trilha } from './api';
import { Contexto, Icone, useSessao } from './comum';
import { Entrar } from './paginas/Entrar';
import { Conta, Perfil, Ranking } from './paginas/Membros';
import { Admin, Certificado, NaoAchei } from './paginas/Outras';
import { Inicio, Trilhas, VerCurso, VerTrilha } from './paginas/Cursos';
import './estilo.css';

const Aula = lazy(() => import('./paginas/Aula'));

function Topo() {
  const { eu, atualizar } = useSessao();
  const navegar = useNavigate();
  async function sair() {
    await api('/sair', 'POST').catch(() => undefined);
    await atualizar();
    navegar('/');
  }
  return (
    <header className="topo">
      <Link to="/" className="marca"><img src="/logo-escuro.png" alt="MyLabs, página inicial" /></Link>
      <nav aria-label="Principal">
        <NavLink to="/" end>Cursos</NavLink>
        <NavLink to="/trilhas">Trilhas</NavLink>
        <NavLink to="/ranking">Ranking</NavLink>
        {eu?.admin && <NavLink to="/admin">Painel</NavLink>}
        {eu ? (
          <>
            <NavLink to={`/membros/${eu.nome}`} className="placar">
              {eu.nome} <span><Icone qual="fogo" /><span className="sr">Dias seguidos:</span> {eu.jogo.sequencia}</span> <span>{eu.jogo.pontos.toLocaleString('pt-BR')} pts</span>
            </NavLink>
            <button className="link" onClick={sair}>Sair</button>
          </>
        ) : <NavLink to="/entrar" className="btn">Entrar</NavLink>}
      </nav>
    </header>
  );
}

function Foco() {
  // Ao trocar de página, leva a leitura ao topo e o foco ao conteúdo.
  const { pathname } = useLocation();
  const primeira = useRef(true);
  useEffect(() => {
    if (primeira.current) { primeira.current = false; return; }
    window.scrollTo(0, 0);
    document.getElementById('conteudo')?.focus({ preventScroll: true });
  }, [pathname]);
  return null;
}

function App() {
  const [eu, setEu] = useState<Eu | null>(null);
  const [cursos, setCursos] = useState<Curso[]>([]);
  const [trilhas, setTrilhas] = useState<Trilha[]>([]);
  const [ganho, setGanho] = useState<Ganho>();
  const [carregando, setCarregando] = useState(true);
  const [falha, setFalha] = useState('');

  const atualizar = useCallback(async () => {
    try {
      setEu(await api<Eu>('/eu'));
    } catch (e) {
      if (e instanceof Falha && e.status === 401) setEu(null);
    }
  }, []);

  useEffect(() => {
    Promise.all([atualizar(), api<Curso[]>('/cursos').then(setCursos), api<Trilha[]>('/trilhas').then(setTrilhas)])
      .catch((e) => setFalha(mensagem(e)))
      .finally(() => setCarregando(false));
  }, [atualizar]);

  const festejar = useCallback((g: Ganho | null | undefined) => {
    if (g && (g.pontos || g.medalhas.length)) setGanho(g);
  }, []);
  useEffect(() => {
    if (!ganho) return;
    const t = setTimeout(() => setGanho(undefined), 6000);
    return () => clearTimeout(t);
  }, [ganho]);

  const valor = useMemo(
    () => ({ eu, cursos, trilhas, carregando, falha, atualizar, festejar }),
    [eu, cursos, trilhas, carregando, falha, atualizar, festejar],
  );
  return (
    <Contexto value={valor}>
      <a className="pular" href="#conteudo">Ir para o conteúdo</a>
      <Topo />
      <Foco />
      <main id="conteudo" tabIndex={-1}>
        <Suspense fallback={<p className="wrap espera">Carregando…</p>}>
          <Routes>
            <Route path="/" element={<Inicio />} />
            <Route path="/cursos/:curso" element={<VerCurso />} />
            <Route path="/cursos/:curso/:aula" element={<Aula />} />
            <Route path="/entrar" element={<Entrar />} />
            <Route path="/criar-conta" element={<Entrar nova />} />
            <Route path="/conta" element={<Conta />} />
            <Route path="/trilhas" element={<Trilhas />} />
            <Route path="/trilhas/:trilha" element={<VerTrilha />} />
            <Route path="/ranking" element={<Ranking />} />
            <Route path="/membros/:nome" element={<Perfil />} />
            <Route path="/certificado/:codigo" element={<Certificado />} />
            <Route path="/admin" element={<Admin />} />
            <Route path="*" element={<NaoAchei />} />
          </Routes>
        </Suspense>
      </main>
      <div className="ganho" role="status">
        {ganho && (
          <button onClick={() => setGanho(undefined)} aria-label="Fechar aviso">
            {ganho.pontos > 0 && <b>+{ganho.pontos} pontos</b>}
            {ganho.nivel && <span>Novo nível: {ganho.nivel}</span>}
            {ganho.medalhas.map((m) => <span key={m.chave}><Icone qual="medalha" /> {m.nome}</span>)}
          </button>
        )}
      </div>
    </Contexto>
  );
}

createRoot(document.getElementById('raiz')!).render(
  <StrictMode><BrowserRouter><App /></BrowserRouter></StrictMode>,
);

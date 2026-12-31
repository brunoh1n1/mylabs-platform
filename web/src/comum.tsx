import DOMPurify from 'dompurify';
import { marked } from 'marked';
import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { api, type Curso, type Eu, type Ganho, mensagem, type Trilha } from './api';

interface Sessao {
  eu: Eu | null; carregando: boolean; cursos: Curso[]; trilhas: Trilha[]; falha: string;
  festejar: (g: Ganho | null | undefined) => void;
  atualizar: () => Promise<void>;
}
export const Contexto = createContext<Sessao>(null!);
export const useSessao = () => useContext(Contexto);

export function useTitulo(titulo: string) {
  useEffect(() => { document.title = titulo ? `${titulo} | MyLabs` : 'MyLabs'; }, [titulo]);
}

export function useBusca<T>(caminho: string) {
  const [estado, mudar] = useState<{ de: string; dados?: T; erro?: string }>({ de: '' });
  useEffect(() => {
    let vivo = true;
    api<T>(caminho).then(
      (dados) => vivo && mudar({ de: caminho, dados }),
      (e) => vivo && mudar({ de: caminho, erro: mensagem(e) }),
    );
    return () => { vivo = false; };
  }, [caminho]);
  return estado.de === caminho ? estado : { de: caminho };
}

export function Texto({ md, linha }: { md: string; linha?: boolean }) {
  const html = useMemo(() => {
    const bruto = linha ? marked.parseInline(md) : marked.parse(md);
    return DOMPurify.sanitize(bruto as string);
  }, [md, linha]);
  return linha
    ? <span dangerouslySetInnerHTML={{ __html: html }} />
    : <div className="texto" dangerouslySetInnerHTML={{ __html: html }} />;
}

export function Aviso({ children }: { children: React.ReactNode }) {
  return children ? <p className="aviso" role="alert">{children}</p> : null;
}

export function Barra({ feitas, total }: { feitas: number; total: number }) {
  const p = total ? Math.round((feitas / total) * 100) : 0;
  return (
    <div className="progresso">
      <div className="trilho" role="progressbar" aria-label="Progresso" aria-valuenow={p} aria-valuemin={0} aria-valuemax={100}>
        <span style={{ width: `${p}%` }} />
      </div>
      <small>{feitas} de {total} aulas</small>
    </div>
  );
}

export const duracao = (m: number) =>
  m < 60 ? `${m} min` : `${Math.floor(m / 60)} h${m % 60 ? ` ${m % 60} min` : ''}`;
export const contar = (eu: Eu | null, curso: Curso) =>
  curso.aulas.filter((a) => eu?.feitas.includes(`${curso.slug}/${a.slug}`)).length;
export const TIPOS = { video: 'Vídeo', leitura: 'Leitura', quiz: 'Quiz', lab: 'Laboratório' } as const;

const DESENHOS = {
  video: 'M4 5h16v14H4zM10 9l5 3-5 3z',
  medalha: 'M8 3l4 6 4-6M12 9a6 6 0 1 0 0 12 6 6 0 0 0 0-12M12 12.500v5',
  fogo: 'M12 3c1 4 5 5.5 5 10.500a5 5 0 0 1-10 0c0-2 1-3 2-4 .3 1.5 1 2 1.5 2 1-2 .5-5 1.5-8.5',
  leitura: 'M5 4h10l4 4v12H5zM9 12h6M9 16h6',
  quiz: 'M9 9a3 3 0 1 1 4.5 2.600c-1 .6-1.5 1.2-1.5 2.400M12 17.500v.01M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18',
  lab: 'M3 5h18v14H3zM7 10l3 2.500L7 15M12.5 15H17',
  feito: 'M5 12.500l4.5 4.500L19 7.5',
};
export function Icone({ qual }: { qual: keyof typeof DESENHOS }) {
  return <svg className={`icone i-${qual}`} viewBox="0 0 24 24" aria-hidden="true"><path d={DESENHOS[qual]} /></svg>;
}

export function Nivel({ jogo }: { jogo: Eu['jogo'] }) {
  const { nivel, pontos } = jogo;
  const p = nivel.proximo ? Math.round(((pontos - nivel.base) / (nivel.proximo - nivel.base)) * 100) : 100;
  return (
    <div className="nivel">
      <p><b>Nível {nivel.numero}: {nivel.nome}</b> <span>{pontos.toLocaleString('pt-BR')} pontos</span></p>
      <div className="trilho" role="progressbar" aria-label="Progresso até o próximo nível" aria-valuenow={p} aria-valuemin={0} aria-valuemax={100}>
        <span style={{ width: `${p}%` }} />
      </div>
      <small>{nivel.proximo ? `Faltam ${(nivel.proximo - pontos).toLocaleString('pt-BR')} para o próximo nível` : 'Você chegou ao último nível'}</small>
    </div>
  );
}

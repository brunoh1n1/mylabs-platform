export type Tipo = 'video' | 'leitura' | 'quiz' | 'lab';
export interface ResumoAula { slug: string; titulo: string; tipo: Tipo; minutos: number; modulo: string; pontos: number }
export interface Curso {
  slug: string; titulo: string; resumo: string; area: string; nivel: string;
  minutos: number; labs: number; pontos: number;
  modulos: { slug: string; titulo: string; resumo: string }[]; aulas: ResumoAula[];
}
export interface Trilha { slug: string; titulo: string; resumo: string; objetivo: string; cursos: string[] }
export interface Tarefa { titulo: string; enunciado: string; dica: string }
export interface Aula extends ResumoAula {
  texto: string;
  perguntas: { pergunta: string; opcoes: string[] }[];
  tarefas: Tarefa[];
  transcricao: string[];
}
export interface Medalha { chave: string; nome: string; descricao: string; quando: string | null }
export interface Jogo {
  pontos: number; sequencia: number; medalhas: Medalha[];
  nivel: { numero: number; nome: string; base: number; proximo: number | null };
}
export interface Ganho { pontos: number; medalhas: { chave: string; nome: string }[]; nivel: string | null }
export interface Eu {
  nome: string; admin: boolean; feitas: string[]; certificados: Record<string, string>;
  visivel: boolean; tem_senha: boolean; redes: string[]; jogo: Jogo;
}
export interface Membro extends Jogo {
  nome: string; desde: string; cursos: string[]; atividade: Record<string, number>;
}
export interface Config { cadastro: string; redes: { chave: string; nome: string }[] }
export interface Lab { curso: string; aula: string; restam: number; pode_renovar: boolean }
export interface Correcao {
  acertos: number; total: number; aprovado: boolean; ganho: Ganho | null;
  correcao: { acertou: boolean; explicacao: string | null }[];
}
export interface Certificado {
  codigo: string; nome: string; curso: string; minutos: number | null; quando: string;
}
export interface Painel {
  usuarios: number; certificados: number;
  executor: { sessoes: number; maximo: number } | null;
  cursos: { curso: string; alunos: number; aulas: number }[];
  recentes: { nome: string; criado: string; aulas: number }[];
}

export class Falha extends Error {
  constructor(public status: number, mensagem: string) { super(mensagem); }
}

export async function api<T>(caminho: string, metodo = 'GET', corpo?: unknown): Promise<T> {
  let r: Response;
  try {
    r = await fetch(`/api${caminho}`, {
      method: metodo,
      headers: corpo === undefined ? {} : { 'Content-Type': 'application/json' },
      body: corpo === undefined ? undefined : JSON.stringify(corpo),
    });
  } catch {
    throw new Falha(0, 'Sem conexão com a plataforma. Verifique sua internet.');
  }
  if (r.status === 204) return undefined as T;
  const dados = await r.json().catch(() => null);
  if (!r.ok) {
    const d = dados?.detail;
    throw new Falha(r.status, typeof d === 'string' ? d : 'Algo deu errado. Tente de novo.');
  }
  return dados as T;
}

export const mensagem = (e: unknown) => (e instanceof Error ? e.message : 'Algo deu errado.');

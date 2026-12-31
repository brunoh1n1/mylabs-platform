import { type FormEvent, useState } from 'react';
import { Link, Navigate, useLocation, useSearchParams } from 'react-router';
import { api, type Config, mensagem } from '../api';
import { Aviso, useBusca, useSessao, useTitulo } from '../comum';

const FALHAS: Record<string, string> = {
  cancelado: 'A entrada foi cancelada. Tente de novo.',
  rede: 'A rede social não confirmou a entrada. Tente de novo.',
  fechado: 'Novas contas não estão disponíveis no momento.',
};

export async function irParaRede(chave: string) {
  const { endereco } = await api<{ endereco: string }>(`/redes/${chave}`, 'POST');
  location.assign(endereco);
}

export function Entrar({ nova }: { nova?: boolean }) {
  const { eu, atualizar } = useSessao();
  const local = useLocation();
  const volta: string = local.state?.volta ?? '/';
  const config = useBusca<Config>('/config').dados;
  const [busca] = useSearchParams();
  const [erro, setErro] = useState(FALHAS[busca.get('falha') ?? ''] ?? '');
  const [indo, setIndo] = useState(false);
  const titulo = nova ? 'Criar conta' : 'Entrar';
  useTitulo(titulo);
  if (eu) return <Navigate to={volta} replace />;

  async function enviar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setIndo(true); setErro('');
    try {
      await api(nova ? '/cadastro' : '/entrar', 'POST', Object.fromEntries(new FormData(e.currentTarget)));
      await atualizar();
    } catch (x) { setErro(mensagem(x)); setIndo(false); }
  }
  if (nova && config?.cadastro === 'fechado') {
    return <div className="wrap secao formulario"><h1>Cadastro fechado</h1><p>Novas contas não estão disponíveis no momento.</p></div>;
  }
  return (
    <div className="wrap secao formulario">
      <h1>{titulo}</h1>
      {!!config?.redes.length && (
        <div className="redes">
          {config.redes.map((r) => (
            <button key={r.chave} className="btn vazio" onClick={() => irParaRede(r.chave).catch((x) => setErro(mensagem(x)))}>
              Continuar com {r.nome}
            </button>
          ))}
          <p>ou use um nome de usuário</p>
        </div>
      )}
      <form onSubmit={enviar} key={titulo}>
        <label>Usuário
          <input name="nome" type="text" required minLength={3} maxLength={30} autoComplete="username" autoCapitalize="none" spellCheck={false} />
        </label>
        {nova && <small>Aparece no certificado e no ranking. Letras, números, ponto, hífen e sublinhado.</small>}
        <label>Senha
          <input name="senha" type="password" required minLength={nova ? 10 : 1} autoComplete={nova ? 'new-password' : 'current-password'} />
        </label>
        {nova && <small>Ao menos 10 caracteres. Não pedimos e-mail, então guarde bem a senha.</small>}
        {nova && config?.cadastro === 'convite' && (
          <label>Código de convite<input name="convite" type="text" required autoComplete="off" /></label>
        )}
        <Aviso>{erro}</Aviso>
        <button className="btn" disabled={indo}>{indo ? 'Aguarde…' : titulo}</button>
      </form>
      <p>{nova
        ? <>Já tem conta? <Link to="/entrar" state={local.state}>Entrar</Link></>
        : config?.cadastro !== 'fechado' && <>Primeira vez aqui? <Link to="/criar-conta" state={local.state}>Criar conta</Link></>}
      </p>
    </div>
  );
}

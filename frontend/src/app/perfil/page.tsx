"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import {
  atualizarPerfil,
  meuPerfil,
  temSessao,
  trocarSenha,
  type Usuario,
} from "@/lib/api";

export default function PerfilPage() {
  const router = useRouter();
  const [usuario, setUsuario] = useState<Usuario | null>(null);
  const [nome, setNome] = useState("");
  const [telefone, setTelefone] = useState("");
  const [nascimento, setNascimento] = useState("");
  const [senhaAtual, setSenhaAtual] = useState("");
  const [novaSenha, setNovaSenha] = useState("");
  const [confirmacao, setConfirmacao] = useState("");
  const [erro, setErro] = useState("");
  const [aviso, setAviso] = useState("");

  useEffect(() => {
    if (!temSessao()) {
      router.replace("/login");
      return;
    }
    meuPerfil()
      .then((u) => {
        setUsuario(u);
        setNome(u.nome || "");
        setTelefone(u.telefone_formatado || u.telefone || "");
        setNascimento(u.data_nascimento || "");
      })
      .catch((e) => setErro(e instanceof Error ? e.message : "Erro ao carregar o perfil."));
  }, [router]);

  async function salvarPerfil(e: React.FormEvent) {
    e.preventDefault();
    setErro("");
    setAviso("");
    try {
      const u = await atualizarPerfil({
        nome: nome.trim(),
        telefone: telefone.trim(),
        data_nascimento: nascimento || null,
      });
      setUsuario(u);
      setAviso("Perfil atualizado.");
    } catch (err) {
      setErro(err instanceof Error ? err.message : "Não foi possível atualizar.");
    }
  }

  async function salvarSenha(e: React.FormEvent) {
    e.preventDefault();
    if (novaSenha !== confirmacao) {
      setErro("As senhas não conferem.");
      return;
    }
    setErro("");
    setAviso("");
    try {
      await trocarSenha(senhaAtual, novaSenha, confirmacao);
      setSenhaAtual("");
      setNovaSenha("");
      setConfirmacao("");
      setAviso("Senha alterada. Nos outros aparelhos, será preciso entrar de novo.");
    } catch (err) {
      setErro(err instanceof Error ? err.message : "Não foi possível trocar a senha.");
    }
  }

  if (!usuario && !erro) return <p className="secundario">Carregando seu perfil…</p>;

  return (
    <div style={{ maxWidth: 520 }}>
      <h1>Meu perfil</h1>
      {usuario && <p className="secundario">{usuario.email}</p>}
      {erro && (
        <p className="aviso-erro" role="alert" style={{ marginTop: 16 }}>
          {erro}
        </p>
      )}
      {aviso && <p className="sucesso" style={{ marginTop: 16 }}>{aviso}</p>}

      <form onSubmit={salvarPerfil} style={{ marginTop: 24 }}>
        <div className="campo">
          <label htmlFor="nome">Nome</label>
          <input id="nome" className="input" value={nome} onChange={(e) => setNome(e.target.value)} />
        </div>
        <div className="campo">
          <label htmlFor="telefone">Telefone</label>
          <input id="telefone" className="input" type="tel" value={telefone}
            onChange={(e) => setTelefone(e.target.value)} placeholder="(86) 99999-0000" />
        </div>
        <div className="campo">
          <label htmlFor="nascimento">Data de nascimento</label>
          <input id="nascimento" className="input" type="date" value={nascimento}
            onChange={(e) => setNascimento(e.target.value)} />
        </div>
        <button className="btn btn-primario" type="submit">Salvar perfil</button>
      </form>

      <h2 style={{ margin: "40px 0 8px" }}>Trocar senha</h2>
      <p className="secundario">
        Se você entrou com o Google e ainda não tem senha, deixe a senha atual em branco para definir uma.
      </p>
      <form onSubmit={salvarSenha} style={{ marginTop: 16 }}>
        <div className="campo">
          <label htmlFor="senha-atual">Senha atual</label>
          <input id="senha-atual" className="input" type="password" autoComplete="current-password"
            value={senhaAtual} onChange={(e) => setSenhaAtual(e.target.value)} />
        </div>
        <div className="campo">
          <label htmlFor="nova-senha">Nova senha</label>
          <input id="nova-senha" className="input" type="password" required minLength={8} autoComplete="new-password"
            value={novaSenha} onChange={(e) => setNovaSenha(e.target.value)} />
        </div>
        <div className="campo">
          <label htmlFor="confirmacao">Confirmar nova senha</label>
          <input id="confirmacao" className="input" type="password" required autoComplete="new-password"
            value={confirmacao} onChange={(e) => setConfirmacao(e.target.value)} />
        </div>
        <button className="btn btn-secundario" type="submit">Trocar senha</button>
      </form>
    </div>
  );
}

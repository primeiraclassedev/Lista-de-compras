"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useState } from "react";
import GoogleButton from "@/components/GoogleButton";
import { cadastrar } from "@/lib/api";

export default function CadastroPage() {
  const router = useRouter();
  const [nome, setNome] = useState("");
  const [email, setEmail] = useState("");
  const [telefone, setTelefone] = useState("");
  const [senha, setSenha] = useState("");
  const [confirmacao, setConfirmacao] = useState("");
  const [erro, setErro] = useState("");
  const [enviando, setEnviando] = useState(false);
  const irParaListas = useCallback(() => router.push("/listas"), [router]);

  async function criar(e: React.FormEvent) {
    e.preventDefault();
    if (senha !== confirmacao) {
      setErro("As senhas não conferem.");
      return;
    }
    setErro("");
    setEnviando(true);
    try {
      await cadastrar({
        nome: nome.trim(),
        email: email.trim(),
        telefone: telefone.trim() || undefined,
        password: senha,
        password_confirm: confirmacao,
      });
      irParaListas();
    } catch (err) {
      setErro(err instanceof Error ? err.message : "Não foi possível criar a conta.");
    } finally {
      setEnviando(false);
    }
  }

  return (
    <div className="auth-caixa">
      <h1>Crie sua conta</h1>
      <p className="secundario">Monte, compartilhe, risque — em minutos.</p>
      <form onSubmit={criar} style={{ marginTop: 24 }}>
        {erro && (
          <p className="aviso-erro" role="alert">
            {erro}
          </p>
        )}
        <div className="campo">
          <label htmlFor="nome">Nome</label>
          <input id="nome" className="input" required autoComplete="name"
            value={nome} onChange={(e) => setNome(e.target.value)} />
        </div>
        <div className="campo">
          <label htmlFor="email">E-mail</label>
          <input id="email" className="input" type="email" required autoComplete="email"
            value={email} onChange={(e) => setEmail(e.target.value)} />
        </div>
        <div className="campo">
          <label htmlFor="telefone">Telefone (opcional)</label>
          <input id="telefone" className="input" type="tel" autoComplete="tel" placeholder="(86) 99999-0000"
            value={telefone} onChange={(e) => setTelefone(e.target.value)} />
        </div>
        <div className="campo">
          <label htmlFor="senha">Senha</label>
          <input id="senha" className="input" type="password" required minLength={8} autoComplete="new-password"
            value={senha} onChange={(e) => setSenha(e.target.value)} />
          <span className="secundario">Pelo menos 8 caracteres, sem ser só números.</span>
        </div>
        <div className="campo">
          <label htmlFor="confirmacao">Confirmar senha</label>
          <input id="confirmacao" className="input" type="password" required autoComplete="new-password"
            value={confirmacao} onChange={(e) => setConfirmacao(e.target.value)} />
        </div>
        <button className="btn btn-primario" type="submit" disabled={enviando} style={{ width: "100%" }}>
          {enviando ? "Criando…" : "Criar conta e entrar"}
        </button>
      </form>
      <GoogleButton onSucesso={irParaListas} />
      <p className="secundario" style={{ marginTop: 24, textAlign: "center" }}>
        Já tem conta? <Link href="/login">Entrar</Link>
      </p>
    </div>
  );
}

"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useState } from "react";
import GoogleButton from "@/components/GoogleButton";
import { login } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const [erro, setErro] = useState("");
  const [enviando, setEnviando] = useState(false);
  const irParaListas = useCallback(() => router.push("/listas"), [router]);

  async function entrar(e: React.FormEvent) {
    e.preventDefault();
    setErro("");
    setEnviando(true);
    try {
      await login(email.trim(), senha);
      irParaListas();
    } catch (err) {
      setErro(err instanceof Error ? err.message : "Não foi possível entrar.");
    } finally {
      setEnviando(false);
    }
  }

  return (
    <div className="auth-caixa">
      <h1>Que bom te ver de novo</h1>
      <p className="secundario">Entre para ver suas listas.</p>
      <form onSubmit={entrar} style={{ marginTop: 24 }}>
        {erro && (
          <p className="aviso-erro" role="alert">
            {erro}
          </p>
        )}
        <div className="campo">
          <label htmlFor="email">E-mail</label>
          <input id="email" className="input" type="email" required autoComplete="email"
            value={email} onChange={(e) => setEmail(e.target.value)} />
        </div>
        <div className="campo">
          <label htmlFor="senha">Senha</label>
          <input id="senha" className="input" type="password" required autoComplete="current-password"
            value={senha} onChange={(e) => setSenha(e.target.value)} />
        </div>
        <button className="btn btn-primario" type="submit" disabled={enviando} style={{ width: "100%" }}>
          {enviando ? "Entrando…" : "Entrar"}
        </button>
      </form>
      <GoogleButton onSucesso={irParaListas} />
      <p className="secundario" style={{ marginTop: 24, textAlign: "center" }}>
        Ainda não tem conta? <Link href="/cadastro">Criar conta</Link>
      </p>
    </div>
  );
}

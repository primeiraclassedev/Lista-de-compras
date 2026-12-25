"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { LogOut, Plus, UserRound } from "lucide-react";
import Logo from "./Logo";
import { logout, temSessao } from "@/lib/api";

export default function Cabecalho() {
  const router = useRouter();
  const pathname = usePathname();
  const [logado, setLogado] = useState(false);

  useEffect(() => {
    setLogado(temSessao());
  }, [pathname]);

  async function sair() {
    await logout();
    setLogado(false);
    router.push("/login");
  }

  return (
    <header className="cabecalho">
      <Logo />
      <nav>
        {logado ? (
          <>
            <Link href="/listas">Minhas listas</Link>
            <Link href="/listas/nova">
              <Plus size={16} style={{ verticalAlign: "-3px" }} /> Nova lista
            </Link>
            <Link href="/perfil" aria-label="Meu perfil">
              <UserRound size={20} />
            </Link>
            <button className="btn btn-secundario btn-pequeno" onClick={sair}>
              <LogOut size={16} /> Sair
            </button>
          </>
        ) : (
          <>
            <Link href="/login">Entrar</Link>
            <Link href="/cadastro">Criar conta</Link>
          </>
        )}
      </nav>
    </header>
  );
}

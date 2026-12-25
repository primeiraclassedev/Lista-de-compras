"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import MontarLista from "@/components/MontarLista";
import { criarLista, temSessao } from "@/lib/api";

export default function NovaListaPage() {
  const router = useRouter();

  useEffect(() => {
    if (!temSessao()) router.replace("/login");
  }, [router]);

  return (
    <div>
      <h1 style={{ marginBottom: 20 }}>Nova lista</h1>
      <MontarLista
        textoSalvar="Salvar lista"
        onSalvar={async (titulo, itens) => {
          const lista = await criarLista(titulo, itens);
          router.push(`/listas/${lista.id}`);
        }}
      />
    </div>
  );
}

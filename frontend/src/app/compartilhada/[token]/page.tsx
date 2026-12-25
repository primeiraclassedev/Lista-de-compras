"use client";

/** Lista compartilhada por link — leitura pública, sem login. */
import Link from "next/link";
import { Suspense, use, useEffect, useState } from "react";
import ItemLista from "@/components/ItemLista";
import { listaCompartilhada, type ListaDetalhe } from "@/lib/api";

function CompartilhadaConteudo({ params }: { params: Promise<{ token: string }> }) {
  const { token } = use(params);
  const [lista, setLista] = useState<ListaDetalhe | null>(null);
  const [erro, setErro] = useState("");

  useEffect(() => {
    listaCompartilhada(token)
      .then(setLista)
      .catch((e) => setErro(e instanceof Error ? e.message : "Lista não encontrada."));
  }, [token]);

  if (erro) return <p className="aviso-erro" role="alert">{erro}</p>;
  if (!lista) return <p className="secundario">Carregando a lista…</p>;

  const pct = lista.total_itens ? Math.round((lista.itens_comprados / lista.total_itens) * 100) : 0;

  return (
    <div>
      <p className="secundario" style={{ margin: 0 }}>Lista compartilhada com você</p>
      <h1 style={{ marginTop: 4 }}>{lista.titulo}</h1>
      <p className="secundario tabular">
        {lista.itens_comprados} de {lista.total_itens} itens comprados
      </p>
      <div className="progresso" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100}>
        <div style={{ width: `${pct}%` }} />
      </div>
      <div style={{ marginTop: 16 }}>
        {lista.itens.map((item) => (
          <ItemLista key={item.id} item={item} />
        ))}
      </div>
      <div className="card" style={{ marginTop: 32, textAlign: "center" }}>
        <p style={{ marginTop: 0 }}>Quer montar as suas listas também?</p>
        <Link href="/cadastro" className="btn btn-primario">
          Criar conta grátis
        </Link>
      </div>
    </div>
  );
}

export default function CompartilhadaPage({ params }: { params: Promise<{ token: string }> }) {
  return (
    <Suspense fallback={<p className="secundario">Carregando…</p>}>
      <CompartilhadaConteudo params={params} />
    </Suspense>
  );
}

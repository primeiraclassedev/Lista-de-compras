"use client";

import Link from "next/link";
import { Copy, Trash2 } from "lucide-react";
import type { ListaResumo } from "@/lib/api";

interface Props {
  lista: ListaResumo;
  onDuplicar: (lista: ListaResumo) => void;
  onApagar: (lista: ListaResumo) => void;
}

export default function CardLista({ lista, onDuplicar, onApagar }: Props) {
  const pct = lista.total_itens ? Math.round((lista.itens_comprados / lista.total_itens) * 100) : 0;
  return (
    <article className="card">
      <Link href={`/listas/${lista.id}`} style={{ textDecoration: "none", color: "inherit" }}>
        <h2 style={{ fontFamily: "var(--font-body)", fontSize: 16, fontWeight: 600 }}>{lista.titulo}</h2>
        <p className="secundario tabular" style={{ margin: "4px 0 0" }}>
          {lista.total_itens} {lista.total_itens === 1 ? "item" : "itens"} · {lista.itens_comprados} comprados
          {lista.concluida ? " · concluída" : ""}
        </p>
        <div className="progresso" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100}>
          <div style={{ width: `${pct}%` }} />
        </div>
      </Link>
      <div className="acoes" style={{ marginTop: 12 }}>
        <button className="btn btn-secundario btn-pequeno" onClick={() => onDuplicar(lista)}>
          <Copy size={15} /> Duplicar
        </button>
        <button className="btn btn-perigo btn-pequeno" onClick={() => onApagar(lista)}>
          <Trash2 size={15} /> Apagar
        </button>
      </div>
    </article>
  );
}

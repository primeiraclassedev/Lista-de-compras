"use client";

import { Check } from "lucide-react";
import type { ItemLista as Item } from "@/lib/api";

interface Props {
  item: Item;
  /** Sem onAlternar, o item é só leitura (lista compartilhada). */
  onAlternar?: (item: Item) => void;
}

export function formatarQuantidade(q: string): string {
  const n = Number(q);
  return Number.isFinite(n) ? n.toLocaleString("pt-BR", { maximumFractionDigits: 2 }) : q;
}

export default function ItemLista({ item, onAlternar }: Props) {
  return (
    <div className="item-lista">
      <button
        type="button"
        className="checkbox"
        data-comprado={item.comprado}
        aria-pressed={item.comprado}
        aria-label={`${item.comprado ? "Desmarcar" : "Marcar como comprado"}: ${item.produto.nome}`}
        disabled={!onAlternar}
        onClick={() => onAlternar?.(item)}
      >
        {item.comprado && <Check size={16} strokeWidth={3} />}
      </button>
      <span className="item-nome" data-comprado={item.comprado}>
        {item.produto.nome}
        {item.especificacao ? <span className="secundario"> — {item.especificacao}</span> : null}
      </span>
      <span className="secundario tabular">
        {formatarQuantidade(item.quantidade)} {item.unidade?.sigla}
      </span>
    </div>
  );
}

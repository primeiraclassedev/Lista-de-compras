"use client";

/** Minhas listas — tela inicial após o login. */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import CardLista from "@/components/CardLista";
import {
  apagarLista,
  duplicarLista,
  minhasListas,
  temSessao,
  type ListaResumo,
} from "@/lib/api";

export default function MinhasListasPage() {
  const router = useRouter();
  const [listas, setListas] = useState<ListaResumo[] | null>(null);
  const [erro, setErro] = useState("");

  useEffect(() => {
    if (!temSessao()) {
      router.replace("/login");
      return;
    }
    minhasListas()
      .then(setListas)
      .catch((e) => setErro(e instanceof Error ? e.message : "Erro ao carregar suas listas."));
  }, [router]);

  async function duplicar(lista: ListaResumo) {
    try {
      const nova = await duplicarLista(lista.id);
      setListas((antes) => (antes ? [nova, ...antes] : antes));
    } catch (e) {
      setErro(e instanceof Error ? e.message : "Não foi possível duplicar.");
    }
  }

  async function apagar(lista: ListaResumo) {
    if (!window.confirm(`Apagar a lista "${lista.titulo}"? Isso não tem volta.`)) return;
    try {
      await apagarLista(lista.id);
      setListas((antes) => antes?.filter((l) => l.id !== lista.id) ?? antes);
    } catch (e) {
      setErro(e instanceof Error ? e.message : "Não foi possível apagar.");
    }
  }

  return (
    <div>
      <div className="linha-topo">
        <h1>Minhas listas</h1>
        <Link href="/listas/nova" className="btn btn-primario">
          <Plus size={18} /> Nova lista
        </Link>
      </div>

      {erro && (
        <p className="aviso-erro" role="alert">
          {erro}
        </p>
      )}
      {listas === null && !erro && <p className="secundario">Carregando suas listas…</p>}
      {listas?.length === 0 && (
        <div className="vazio">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src="/simbolo.svg" alt="" width={72} height={72} />
          <p>Nenhuma lista ainda. Monte a primeira em minutos.</p>
          <Link href="/listas/nova" className="btn btn-primario">
            <Plus size={18} /> Criar minha primeira lista
          </Link>
        </div>
      )}
      <div className="grade-listas">
        {listas?.map((lista) => (
          <CardLista key={lista.id} lista={lista} onDuplicar={duplicar} onApagar={apagar} />
        ))}
      </div>
    </div>
  );
}

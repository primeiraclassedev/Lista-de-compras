"use client";

/**
 * Detalhe da lista: função "comprar" (risque item a item no mercado),
 * editar (montador pré-preenchido), duplicar, apagar e compartilhar.
 */
import { Suspense, use, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Copy, Link2, Pencil, Trash2 } from "lucide-react";
import ItemLista from "@/components/ItemLista";
import MontarLista, { type ItemSelecionado } from "@/components/MontarLista";
import {
  apagarLista,
  detalheLista,
  duplicarLista,
  marcarComprado,
  salvarLista,
  temSessao,
  type ItemLista as Item,
  type ListaDetalhe,
} from "@/lib/api";

function DetalheListaConteudo({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const [lista, setLista] = useState<ListaDetalhe | null>(null);
  const [editando, setEditando] = useState(false);
  const [erro, setErro] = useState("");
  const [aviso, setAviso] = useState("");

  useEffect(() => {
    if (!temSessao()) {
      router.replace("/login");
      return;
    }
    detalheLista(id)
      .then(setLista)
      .catch((e) => setErro(e instanceof Error ? e.message : "Erro ao carregar a lista."));
  }, [id, router]);

  async function alternar(item: Item) {
    if (!lista) return;
    // Otimista: risca na hora, confirma com a API em seguida.
    setLista({
      ...lista,
      itens: lista.itens.map((i) => (i.id === item.id ? { ...i, comprado: !i.comprado } : i)),
      itens_comprados: lista.itens_comprados + (item.comprado ? -1 : 1),
    });
    try {
      await marcarComprado(lista.id, item.id, !item.comprado);
    } catch (e) {
      setErro(e instanceof Error ? e.message : "Não foi possível salvar a marcação.");
      detalheLista(id).then(setLista).catch(() => {});
    }
  }

  async function compartilhar() {
    if (!lista?.token_compartilhamento) return;
    const url = `${window.location.origin}/compartilhada/${lista.token_compartilhamento}`;
    try {
      await navigator.clipboard.writeText(url);
      setAviso("Link de compartilhamento copiado.");
    } catch {
      setAviso(url);
    }
  }

  async function duplicar() {
    if (!lista) return;
    const nova = await duplicarLista(lista.id);
    router.push(`/listas/${nova.id}`);
  }

  async function apagar() {
    if (!lista || !window.confirm(`Apagar a lista "${lista.titulo}"? Isso não tem volta.`)) return;
    await apagarLista(lista.id);
    router.push("/listas");
  }

  if (erro && !lista) return <p className="aviso-erro" role="alert">{erro}</p>;
  if (!lista) return <p className="secundario">Carregando a lista…</p>;

  if (editando) {
    const iniciais: ItemSelecionado[] = lista.itens.map((i) => ({
      produto: i.produto,
      quantidade: Number(i.quantidade) || 1,
      unidade_id: i.unidade.id,
      especificacao: i.especificacao || "",
      comprado: i.comprado,
    }));
    return (
      <div>
        <h1 style={{ marginBottom: 20 }}>Editar lista</h1>
        <MontarLista
          tituloInicial={lista.titulo}
          selecionadosIniciais={iniciais}
          textoSalvar="Salvar modificações"
          onSalvar={async (titulo, itens) => {
            const atualizada = await salvarLista(lista.id, titulo, itens, lista.concluida);
            setLista(atualizada);
            setEditando(false);
          }}
        />
      </div>
    );
  }

  const pct = lista.total_itens ? Math.round((lista.itens_comprados / lista.total_itens) * 100) : 0;

  return (
    <div>
      <div className="linha-topo">
        <h1>{lista.titulo}</h1>
        <div className="acoes">
          <button className="btn btn-secundario btn-pequeno" onClick={() => setEditando(true)}>
            <Pencil size={15} /> Editar
          </button>
          <button className="btn btn-secundario btn-pequeno" onClick={compartilhar}>
            <Link2 size={15} /> Compartilhar
          </button>
          <button className="btn btn-secundario btn-pequeno" onClick={duplicar}>
            <Copy size={15} /> Duplicar
          </button>
          <button className="btn btn-perigo btn-pequeno" onClick={apagar}>
            <Trash2 size={15} /> Apagar
          </button>
        </div>
      </div>

      <p className="secundario tabular" style={{ margin: 0 }}>
        {lista.itens_comprados} de {lista.total_itens} itens comprados
        {pct === 100 && lista.total_itens > 0 ? " — lista feita! 🎉" : ""}
      </p>
      <div className="progresso" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100}>
        <div style={{ width: `${pct}%` }} />
      </div>

      {aviso && <p className="sucesso" style={{ marginTop: 12 }}>{aviso}</p>}
      {erro && <p className="aviso-erro" role="alert" style={{ marginTop: 12 }}>{erro}</p>}

      <div style={{ marginTop: 16 }}>
        {lista.itens.length === 0 && (
          <p className="secundario">Lista vazia. Toque em Editar para adicionar produtos.</p>
        )}
        {lista.itens.map((item) => (
          <ItemLista key={item.id} item={item} onAlternar={alternar} />
        ))}
      </div>
    </div>
  );
}

export default function DetalheListaPage({ params }: { params: Promise<{ id: string }> }) {
  return (
    <Suspense fallback={<p className="secundario">Carregando…</p>}>
      <DetalheListaConteudo params={params} />
    </Suspense>
  );
}

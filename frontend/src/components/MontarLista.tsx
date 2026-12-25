"use client";

/**
 * Montador de lista: escolher categorias, marcar produtos e ajustar
 * quantidade/unidade de cada item. Usado em /listas/nova e na edição.
 */
import { useCallback, useEffect, useMemo, useState } from "react";
import { Check, Search } from "lucide-react";
import {
  listarCategorias,
  listarUnidades,
  produtosDaCategoria,
  type Categoria,
  type ItemEntrada,
  type Produto,
  type Unidade,
} from "@/lib/api";
import { iconeCategoria } from "@/lib/categorias";

export interface ItemSelecionado {
  produto: Produto;
  quantidade: number;
  unidade_id: number;
  especificacao: string;
  comprado: boolean;
}

interface Props {
  tituloInicial?: string;
  selecionadosIniciais?: ItemSelecionado[];
  textoSalvar: string;
  onSalvar: (titulo: string, itens: ItemEntrada[]) => Promise<void>;
}

export default function MontarLista({ tituloInicial = "", selecionadosIniciais = [], textoSalvar, onSalvar }: Props) {
  const [titulo, setTitulo] = useState(tituloInicial);
  const [categorias, setCategorias] = useState<Categoria[]>([]);
  const [unidades, setUnidades] = useState<Unidade[]>([]);
  const [abertas, setAbertas] = useState<Set<number>>(new Set());
  const [produtosPorCategoria, setProdutosPorCategoria] = useState<Record<number, Produto[]>>({});
  const [busca, setBusca] = useState("");
  const [selecionados, setSelecionados] = useState<Map<number, ItemSelecionado>>(
    () => new Map(selecionadosIniciais.map((i) => [i.produto.id, i])),
  );
  const [erro, setErro] = useState("");
  const [salvando, setSalvando] = useState(false);

  useEffect(() => {
    Promise.all([listarCategorias(), listarUnidades()])
      .then(([cats, uns]) => {
        setCategorias(cats);
        setUnidades(uns);
      })
      .catch((e) => setErro(e instanceof Error ? e.message : "Erro ao carregar o catálogo."));
  }, []);

  const alternarCategoria = useCallback(
    async (categoria: Categoria) => {
      setAbertas((antes) => {
        const novo = new Set(antes);
        if (novo.has(categoria.id)) novo.delete(categoria.id);
        else novo.add(categoria.id);
        return novo;
      });
      if (!produtosPorCategoria[categoria.id]) {
        try {
          const produtos = await produtosDaCategoria(categoria.id);
          setProdutosPorCategoria((antes) => ({ ...antes, [categoria.id]: produtos }));
        } catch (e) {
          setErro(e instanceof Error ? e.message : "Erro ao carregar produtos.");
        }
      }
    },
    [produtosPorCategoria],
  );

  function alternarProduto(produto: Produto) {
    setSelecionados((antes) => {
      const novo = new Map(antes);
      if (novo.has(produto.id)) {
        novo.delete(produto.id);
      } else {
        novo.set(produto.id, {
          produto,
          quantidade: 1,
          unidade_id: produto.unidade_padrao?.id ?? unidades[0]?.id ?? 0,
          especificacao: "",
          comprado: false,
        });
      }
      return novo;
    });
  }

  function ajustar(produtoId: number, mudanca: Partial<ItemSelecionado>) {
    setSelecionados((antes) => {
      const atual = antes.get(produtoId);
      if (!atual) return antes;
      const novo = new Map(antes);
      novo.set(produtoId, { ...atual, ...mudanca });
      return novo;
    });
  }

  const termo = busca.trim().toLowerCase();
  const categoriasVisiveis = useMemo(
    () => categorias.filter((c) => abertas.has(c.id)),
    [categorias, abertas],
  );

  async function salvar() {
    if (!titulo.trim()) {
      setErro("Dê um título para a lista (ex.: Compras da semana).");
      return;
    }
    setErro("");
    setSalvando(true);
    try {
      const itens: ItemEntrada[] = [...selecionados.values()].map((i, indice) => ({
        produto_id: i.produto.id,
        quantidade: i.quantidade > 0 ? i.quantidade : 1,
        unidade_id: i.unidade_id,
        especificacao: i.especificacao,
        comprado: i.comprado,
        ordem: indice,
      }));
      await onSalvar(titulo.trim(), itens);
    } catch (e) {
      setErro(e instanceof Error ? e.message : "Não foi possível salvar a lista.");
    } finally {
      setSalvando(false);
    }
  }

  return (
    <div>
      <div className="campo">
        <label htmlFor="titulo">Título da lista</label>
        <input
          id="titulo"
          className="input"
          placeholder="Ex.: Compras da semana"
          value={titulo}
          onChange={(e) => setTitulo(e.target.value)}
        />
      </div>

      <h2 style={{ margin: "24px 0 12px" }}>1. Escolha as categorias</h2>
      <div className="chips">
        {categorias.map((categoria) => {
          const Icone = iconeCategoria(categoria.nome);
          return (
            <button
              key={categoria.id}
              type="button"
              className="chip"
              aria-pressed={abertas.has(categoria.id)}
              onClick={() => alternarCategoria(categoria)}
            >
              <Icone size={18} /> {categoria.nome}
            </button>
          );
        })}
      </div>

      {categoriasVisiveis.length > 0 && (
        <>
          <h2 style={{ margin: "28px 0 12px" }}>2. Marque os produtos e ajuste as quantidades</h2>
          <div className="campo">
            <label htmlFor="busca">
              <Search size={15} style={{ verticalAlign: "-2px" }} /> Buscar nas categorias abertas
            </label>
            <input
              id="busca"
              className="input"
              placeholder="Ex.: arroz, leite, sabão…"
              value={busca}
              onChange={(e) => setBusca(e.target.value)}
            />
          </div>
        </>
      )}

      {categoriasVisiveis.map((categoria) => {
        const produtos = (produtosPorCategoria[categoria.id] || []).filter(
          (p) => !termo || p.nome.toLowerCase().includes(termo),
        );
        const Icone = iconeCategoria(categoria.nome);
        return (
          <section key={categoria.id} style={{ marginTop: 20 }}>
            <h3 style={{ fontSize: 17, display: "flex", alignItems: "center", gap: 8 }}>
              <Icone size={19} /> {categoria.nome}
            </h3>
            {produtos.length === 0 && <p className="secundario">Nenhum produto encontrado aqui.</p>}
            {produtos.map((produto) => {
              const sel = selecionados.get(produto.id);
              return (
                <div key={produto.id} className="produto-linha">
                  <button
                    type="button"
                    className="checkbox"
                    data-comprado={!!sel}
                    aria-pressed={!!sel}
                    aria-label={`${sel ? "Remover" : "Adicionar"} ${produto.nome}`}
                    onClick={() => alternarProduto(produto)}
                  >
                    {sel && <Check size={16} strokeWidth={3} />}
                  </button>
                  <span style={{ flex: 1, fontWeight: sel ? 600 : 400 }}>{produto.nome}</span>
                  {sel && (
                    <>
                      <input
                        className="input qtd tabular"
                        type="number"
                        min="0.01"
                        step="any"
                        aria-label={`Quantidade de ${produto.nome}`}
                        value={sel.quantidade}
                        onChange={(e) => ajustar(produto.id, { quantidade: Number(e.target.value) })}
                      />
                      <select
                        className="input"
                        aria-label={`Unidade de ${produto.nome}`}
                        value={sel.unidade_id}
                        onChange={(e) => ajustar(produto.id, { unidade_id: Number(e.target.value) })}
                      >
                        {unidades.map((u) => (
                          <option key={u.id} value={u.id}>
                            {u.sigla}
                          </option>
                        ))}
                      </select>
                    </>
                  )}
                </div>
              );
            })}
          </section>
        );
      })}

      {erro && (
        <p className="aviso-erro" role="alert" style={{ marginTop: 20 }}>
          {erro}
        </p>
      )}

      <div className="barra-salvar">
        <span className="tabular" style={{ fontWeight: 600 }}>
          {selecionados.size} {selecionados.size === 1 ? "item selecionado" : "itens selecionados"}
        </span>
        <button className="btn btn-primario" onClick={salvar} disabled={salvando}>
          {salvando ? "Salvando…" : textoSalvar}
        </button>
      </div>
    </div>
  );
}

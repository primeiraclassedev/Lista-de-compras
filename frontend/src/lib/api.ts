/**
 * Cliente da API do Lista Feita (Django + DRF + JWT).
 *
 * - Base URL vem de NEXT_PUBLIC_API_URL (ver .env.example).
 * - Tokens ficam no localStorage; em 401, tenta renovar com o refresh
 *   (rotação: o refresh antigo é invalidado a cada uso) e repete a chamada.
 * - Erros do DRF viram ApiError com mensagem legível em pt-BR.
 */

const BASE = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api").replace(/\/$/, "");
const CHAVE_ACCESS = "lista-feita:access";
const CHAVE_REFRESH = "lista-feita:refresh";

export interface Usuario {
  id: number;
  nome: string;
  primeiro_nome?: string;
  email: string;
  telefone?: string;
  telefone_formatado?: string;
  data_nascimento?: string | null;
  foto?: string | null;
}

export interface Categoria {
  id: number;
  nome: string;
  slug?: string;
  icone?: string;
  cor?: string;
  ordem?: number;
}

export interface Unidade {
  id: number;
  nome: string;
  sigla: string;
}

export interface Produto {
  id: number;
  nome: string;
  categoria: number | Categoria;
  unidade_padrao?: Unidade | null;
  ativo?: boolean;
}

export interface ItemLista {
  id: number;
  produto: Produto;
  quantidade: string;
  unidade: Unidade;
  especificacao?: string;
  comprado: boolean;
  ordem?: number;
}

export interface ListaResumo {
  id: string;
  titulo: string;
  concluida: boolean;
  total_itens: number;
  itens_comprados: number;
  data_criacao?: string;
  atualizada_em?: string;
  token_compartilhamento?: string;
}

export interface ListaDetalhe extends ListaResumo {
  itens: ItemLista[];
}

export interface ItemEntrada {
  produto_id: number;
  quantidade: number;
  unidade_id: number;
  especificacao?: string;
  comprado?: boolean;
  ordem?: number;
}

interface RespostaAuth {
  usuario: Usuario;
  access: string;
  refresh: string;
}

export class ApiError extends Error {
  status: number;
  constructor(status: number, mensagem: string) {
    super(mensagem);
    this.status = status;
  }
}

export function temSessao(): boolean {
  return typeof window !== "undefined" && !!localStorage.getItem(CHAVE_ACCESS);
}

function salvarTokens(access: string, refresh: string) {
  localStorage.setItem(CHAVE_ACCESS, access);
  localStorage.setItem(CHAVE_REFRESH, refresh);
}

export function limparSessao() {
  localStorage.removeItem(CHAVE_ACCESS);
  localStorage.removeItem(CHAVE_REFRESH);
}

function mensagemDeErro(corpo: unknown, status: number): string {
  if (corpo && typeof corpo === "object") {
    const obj = corpo as Record<string, unknown>;
    if (typeof obj.detail === "string") return obj.detail;
    const partes: string[] = [];
    for (const [campo, valor] of Object.entries(obj)) {
      const textos = Array.isArray(valor) ? valor : [valor];
      for (const t of textos) {
        if (typeof t === "string") partes.push(campo === "non_field_errors" ? t : `${t}`);
      }
    }
    if (partes.length) return partes.join(" ");
  }
  if (status === 401) return "Sua sessão expirou. Entre novamente.";
  if (status === 404) return "Não encontramos o que você procura.";
  return "Algo deu errado. Tente novamente.";
}

async function renovarAccess(): Promise<boolean> {
  const refresh = localStorage.getItem(CHAVE_REFRESH);
  if (!refresh) return false;
  try {
    const resp = await fetch(`${BASE}/auth/token/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh }),
    });
    if (!resp.ok) return false;
    const dados = await resp.json();
    // Rotação ligada no back: a resposta traz um refresh novo.
    salvarTokens(dados.access, dados.refresh || refresh);
    return true;
  } catch {
    return false;
  }
}

interface Opcoes {
  method?: string;
  body?: unknown;
  auth?: boolean; // false = rota pública (ex.: lista compartilhada)
}

async function request<T>(caminho: string, opcoes: Opcoes = {}, jaTentou = false): Promise<T> {
  const headers: Record<string, string> = {};
  if (opcoes.body !== undefined) headers["Content-Type"] = "application/json";
  if (opcoes.auth !== false) {
    const access = typeof window !== "undefined" ? localStorage.getItem(CHAVE_ACCESS) : null;
    if (access) headers.Authorization = `Bearer ${access}`;
  }

  let resp: Response;
  try {
    resp = await fetch(`${BASE}${caminho}`, {
      method: opcoes.method || "GET",
      headers,
      body: opcoes.body !== undefined ? JSON.stringify(opcoes.body) : undefined,
    });
  } catch {
    throw new ApiError(0, "Não consegui falar com o servidor. O back-end está rodando?");
  }

  if (resp.status === 401 && opcoes.auth !== false && !jaTentou) {
    if (await renovarAccess()) return request<T>(caminho, opcoes, true);
    limparSessao();
    if (typeof window !== "undefined" && !window.location.pathname.startsWith("/login")) {
      window.location.href = "/login";
    }
  }

  if (resp.status === 204) return undefined as T;
  const corpo = await resp.json().catch(() => null);
  if (!resp.ok) throw new ApiError(resp.status, mensagemDeErro(corpo, resp.status));
  return corpo as T;
}

/* ---------------- Autenticação e perfil ---------------- */

export async function cadastrar(dados: {
  nome: string;
  email: string;
  telefone?: string;
  password: string;
  password_confirm: string;
}): Promise<Usuario> {
  const r = await request<RespostaAuth>("/auth/cadastro/", { method: "POST", body: dados, auth: false });
  salvarTokens(r.access, r.refresh);
  return r.usuario;
}

export async function login(email: string, password: string): Promise<Usuario> {
  const r = await request<RespostaAuth>("/auth/login/", {
    method: "POST",
    body: { email, password },
    auth: false,
  });
  salvarTokens(r.access, r.refresh);
  return r.usuario;
}

export async function loginGoogle(idToken: string): Promise<Usuario> {
  const r = await request<RespostaAuth>("/auth/google/", {
    method: "POST",
    body: { id_token: idToken },
    auth: false,
  });
  salvarTokens(r.access, r.refresh);
  return r.usuario;
}

export async function logout(): Promise<void> {
  const refresh = localStorage.getItem(CHAVE_REFRESH);
  try {
    if (refresh) await request("/auth/logout/", { method: "POST", body: { refresh } });
  } finally {
    limparSessao();
  }
}

export const meuPerfil = () => request<Usuario>("/auth/me/");

export const atualizarPerfil = (dados: Partial<Pick<Usuario, "nome" | "telefone" | "data_nascimento">>) =>
  request<Usuario>("/auth/me/", { method: "PATCH", body: dados });

export const trocarSenha = (senha_atual: string, nova_senha: string, nova_senha_confirmacao: string) =>
  request<{ detail: string }>("/auth/trocar-senha/", {
    method: "POST",
    body: { senha_atual, nova_senha, nova_senha_confirmacao },
  });

/* ---------------- Catálogo ---------------- */

export const listarCategorias = () => request<Categoria[]>("/categorias/");
export const listarUnidades = () => request<Unidade[]>("/unidades-medida/");
export const produtosDaCategoria = (categoriaId: number, busca = "") =>
  request<Produto[]>(`/categorias/${categoriaId}/produtos/${busca ? `?search=${encodeURIComponent(busca)}` : ""}`);

/* ---------------- Listas ---------------- */

export async function minhasListas(): Promise<ListaResumo[]> {
  const r = await request<{ results: ListaResumo[] } | ListaResumo[]>("/listas/");
  return Array.isArray(r) ? r : r.results;
}

export const criarLista = (titulo: string, itens: ItemEntrada[]) =>
  request<ListaDetalhe>("/listas/", { method: "POST", body: { titulo, itens } });

export const detalheLista = (id: string) => request<ListaDetalhe>(`/listas/${id}/`);

/** PUT com itens substitui o conjunto inteiro — é o "salvar as modificações". */
export const salvarLista = (id: string, titulo: string, itens: ItemEntrada[], concluida?: boolean) =>
  request<ListaDetalhe>(`/listas/${id}/`, { method: "PUT", body: { titulo, itens, concluida } });

export const apagarLista = (id: string) => request<void>(`/listas/${id}/`, { method: "DELETE" });

export const duplicarLista = (id: string, titulo?: string) =>
  request<ListaDetalhe>(`/listas/${id}/duplicar/`, { method: "POST", body: titulo ? { titulo } : {} });

export const marcarComprado = (listaId: string, itemId: number, comprado: boolean) =>
  request<ItemLista>(`/listas/${listaId}/itens/${itemId}/comprar/`, {
    method: "POST",
    body: { comprado },
  });

export const listaCompartilhada = (token: string) =>
  request<ListaDetalhe>(`/listas/compartilhada/${token}/`, { auth: false });

# Lista Feita — front-end

App web do **Lista Feita** (*monte, compartilhe, risque*), em Next.js 16
(App Router) + React 19 + TypeScript, consumindo a API Django de
[`../backend`](../backend/README.md). Visão geral do projeto no
[README da raiz](../README.md).

## Como rodar

Pré-requisito: a API rodando (ver `backend/README.md`) e Node 20+.

```bash
cd frontend
npm install
cp .env.example .env.local      # Windows: Copy-Item .env.example .env.local
npm run dev                     # http://localhost:3000
```

Outros comandos: `npm run build` (build de produção) e `npm start`
(serve o build).

## Variáveis de ambiente (`.env.local`)

| Variável | Descrição |
| --- | --- |
| `NEXT_PUBLIC_API_URL` | URL da API Django, sem barra no final. Desenvolvimento: `http://localhost:8000/api` |
| `NEXT_PUBLIC_GOOGLE_CLIENT_ID` | Mesmo ID do cliente OAuth 2.0 configurado no `.env` do back-end. Vazio esconde o botão "Entrar com Google" |
| `NEXT_PUBLIC_SITE_URL` | URL pública do front, usada nas imagens de compartilhamento (OG) |

## Telas

| Rota | O que faz |
| --- | --- |
| `/login` e `/cadastro` | Entrar (e-mail/senha ou Google) e criar conta |
| `/` | Minhas listas, com progresso de itens comprados |
| `/listas/nova` | Montar lista: categorias → produtos → quantidades/unidades → salvar |
| `/listas/[id]` | Comprar riscando itens, editar, duplicar, apagar e compartilhar |
| `/perfil` | Dados do usuário e troca de senha |
| `/compartilhada/[token]` | Lista pública pelo link de compartilhamento, só leitura |

## Estrutura

```
frontend/
├── public/             # logo, favicon, ícones PWA, manifest.webmanifest, og.png
├── identidade/         # arquivos-fonte da identidade visual + IDENTIDADE.md
└── src/
    ├── app/            # telas (App Router), layout e globals.css (tokens)
    ├── components/     # Logo, cabeçalho, card de lista, item, montador, botão Google
    └── lib/            # api.ts (cliente da API, JWT com refresh automático)
                        # categorias.ts (ícone Lucide das 17 categorias)
```

Sem Tailwind e sem biblioteca de UI: CSS próprio com os tokens da
identidade em `src/app/globals.css` (light/dark), fontes Bricolage
Grotesque + Inter via `next/font/google` e ícones `lucide-react`.

## Identidade visual

Verde Feira `#175C3A`, Amarelo Milho `#F2B33D`, Papel `#FAF6EE` e Tinta
`#1E2A24`. Guia completo (paleta, tipografia, logo, componentes e
tokens) em [`identidade/IDENTIDADE.md`](identidade/IDENTIDADE.md).

<p align="center">
  <img src="frontend/public/logo.svg" alt="Lista Feita" width="320">
</p>

# Lista Feita

**Monte, compartilhe, risque.**

Aplicativo de lista de compras da **Primeira Classe — Desenvolvimento de
Sistemas**: o usuário se cadastra (ou entra com o Google), monta listas
escolhendo produtos por categoria a partir de um catálogo com 590 itens,
define quantidade e unidade de cada item, edita, duplica, apaga e usa a
função **comprar** para riscar o que já pegou. A lista também pode ser
compartilhada por link, sem precisar de login para ver.

## Stack

| Parte | Tecnologia |
| --- | --- |
| Back-end | Python 3 · Django 6.1 · Django REST Framework 3.18 · JWT (simplejwt, com blacklist e rotação de refresh) · login com Google (google-auth) · SQLite em desenvolvimento |
| Front-end | Next.js 16 (App Router) · React 19 · TypeScript · CSS próprio com tokens da identidade · ícones Lucide |

## Estrutura do monorepo

```
Lista-de-compras/
├── backend/            # API Django/DRF (ver backend/README.md)
│   ├── core/           # models, serializers, views, urls, tests, commands
│   └── setup/          # settings e urls do projeto
└── frontend/           # App Next.js (ver frontend/README.md)
    ├── public/         # logo, favicon, ícones PWA, manifest, OG
    ├── identidade/     # arquivos-fonte da identidade visual
    └── src/            # app/ (telas), components/, lib/ (cliente da API)
```

## Como rodar

Pré-requisitos: Python 3.12+ e Node 20+.

### 1. Back-end (terminal 1)

```bash
git clone https://github.com/primeiraclassedev/Lista-de-compras.git
cd Lista-de-compras/backend

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # ajuste SECRET_KEY, ALLOWED_HOSTS e GOOGLE_CLIENT_ID
                                # Windows: Copy-Item .env.example .env

python manage.py migrate

# Carga inicial: 17 categorias, unidades de medida e o catálogo
# com 590 produtos (nenhuma categoria vazia). Comandos idempotentes.
python manage.py criar_categorias
python manage.py criar_unidades_de_medida
python manage.py criar_produtos

python manage.py runserver      # API em http://127.0.0.1:8000/api/
```

### 2. Front-end (terminal 2)

```bash
cd Lista-de-compras/frontend
npm install
cp .env.example .env.local      # Windows: Copy-Item .env.example .env.local
npm run dev                     # app em http://localhost:3000
```

O `.env.local` aponta para a API (`NEXT_PUBLIC_API_URL`) e traz o
`NEXT_PUBLIC_GOOGLE_CLIENT_ID` — o mesmo ID configurado no `.env` do
back-end. Sem ele, o botão "Entrar com Google" simplesmente não aparece.

## Testes

Suíte automatizada do back-end — 88 testes, sem dependência nova:

```bash
cd backend
python manage.py test core                    # suíte inteira
python manage.py test core.tests.test_auth    # um arquivo
python manage.py test core -v 2               # nome de cada teste
```

Cobertura: autenticação (cadastro, login, logout, refresh com rotação e
login com Google), catálogo, listas (CRUD, duplicar, comprar item/lote,
compartilhamento por token e isolamento entre usuários), perfil e troca
de senha, models e os commands de carga.

## Identidade visual

A lista de papel da feira resolvida no celular: sacola verde com a linha
da lista e o check amarelo do item riscado.

| Cor | Hex | Uso |
| --- | --- | --- |
| Verde Feira | `#175C3A` | primária — botões, logo, destaques |
| Amarelo Milho | `#F2B33D` | acento — check do "comprado", progresso (só preenchimento, nunca texto) |
| Papel | `#FAF6EE` | fundo |
| Tinta | `#1E2A24` | texto |

Fontes: **Bricolage Grotesque** (títulos e logo) e **Inter** (texto),
ambas do Google Fonts. Tema escuro mapeado nos tokens de
`frontend/src/app/globals.css`. Guia completo em
[`frontend/identidade/IDENTIDADE.md`](frontend/identidade/IDENTIDADE.md).

## Documentação

- [`backend/README.md`](backend/README.md) — endpoints, modelos, variáveis de ambiente
- [`frontend/README.md`](frontend/README.md) — telas, estrutura e ambiente do front

## Próximos passos

- [x] API completa (auth, catálogo, listas, perfil) com testes automatizados
- [x] Catálogo inicial de 590 produtos nas 17 categorias
- [x] Front-end Next.js com identidade Lista Feita
- [ ] Configuração de produção (PostgreSQL, `DEBUG=False`, hosts e CORS restritos, deploy)

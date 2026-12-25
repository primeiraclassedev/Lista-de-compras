# Correção do repositório — Lista Feita

Pacote para aplicar por cima do commit `1467f8d` ("atualizando
repositório"), extraindo o zip **na raiz do repositório** e sobrescrevendo.
Ele resolve os dois bloqueios da revisão de 25/12/2026 e a limpeza
combinada. Nada aqui commita sozinho: os comandos estão no fim.

## O que o pacote corrige

### Bloqueio 1 — `frontend/src/lib/` fora do repositório

O `.gitignore` da raiz (template Python) tinha os padrões `lib/`,
`lib64/`, `[Ll]ib` e `[Ll]ib64`, que casam com **qualquer** pasta `lib` —
incluindo `frontend/src/lib/`, onde ficam `api.ts` e `categorias.ts`
(importados por 12 arquivos do front). Um clone limpo não compilava.

- `.gitignore` da raiz: os quatro padrões foram escopados para a raiz
  (`/lib/`, `/lib64/`, `/[Ll]ib/`, `/[Ll]ib64/` — continuam ignorando
  venv/packaging Python na raiz) e ganhou exceções explícitas
  `!frontend/src/lib/`, `!frontend/src/lib/**` e `!.env.example`.
- `frontend/.gitignore`: `!.env.example` logo depois do `.env*`, para o
  exemplo ser versionado (`.env.local` continua ignorado).
- `frontend/src/lib/api.ts`, `frontend/src/lib/categorias.ts` e
  `frontend/.env.example` vão no pacote (originais do kit), então mesmo
  se os da sua máquina divergirem, os corretos entram.

`backend/.env` e `frontend/.env.local` continuam ignorados — conferido
com `git check-ignore`.

### Bloqueio 2 — migration inicial ausente

`backend/core/migrations/` só tinha `__init__.py`; num clone limpo,
`migrate` e `test` quebravam com `ValueError: Dependency on app with no
migrations: core`. O pacote traz `backend/core/migrations/0001_initial.py`
gerada dos models atuais (6 models, dependência `auth 0012` por causa do
usuário customizado). Com ela, `python manage.py migrate` funciona direto,
sem `makemigrations`.

### READMEs e nome do produto

- `README.md` **na raiz**, apresentando o Lista Feita (logo, tagline,
  stack, estrutura do monorepo, como rodar back e front, carga do
  catálogo, testes, identidade e próximos passos). A página do GitHub
  deixa de mostrar só as pastas.
- `backend/README.md` corrigido: título "Lista Feita — API (back-end)",
  caminhos com `cd Lista-de-compras/backend`, front marcado como feito,
  link para o README da raiz.
- `frontend/README.md` próprio, substituindo o genérico do
  create-next-app (que falava até da fonte Geist).
- `frontend/package.json` com `"name": "lista-feita"` (só o nome muda).
  Se o `package-lock.json` ficar com o nome antigo, o próximo
  `npm install` atualiza sozinho — commite ele junto se mudar.

### Warning `staticfiles.W004`

`STATICFILES_DIRS` aponta para `backend/static/`, que não existia. O
pacote cria `backend/static/.gitkeep` — menos invasivo que mexer no
`settings.py`, e a pasta fica pronta para arquivos estáticos futuros.

## Arquivos para apagar (zip não apaga)

Sobras do create-next-app e duplicação. Da raiz do repositório:

```powershell
git rm frontend/public/next.svg frontend/public/vercel.svg frontend/public/globe.svg frontend/public/window.svg frontend/public/file.svg
git rm frontend/src/app/page.module.css
git rm frontend/src/app/favicon.ico
git rm frontend/IDENTIDADE.md
```

- `frontend/src/app/favicon.ico` (15 KB, padrão do Next) competia com o
  favicon da identidade em `frontend/public/` — o da identidade fica.
- `frontend/IDENTIDADE.md` é duplicata de
  `frontend/identidade/IDENTIDADE.md`, que continua como fonte.

O `frontend/AGENTS.md` (gerado pelo Next 16) foi mantido de propósito:
ele orienta agentes de IA que mexerem no front. Apague se não quiser.

## Descrição e topics do GitHub (colar nas configurações)

Descrição (Settings → General, ou engrenagem ao lado de "About"):

```
Lista Feita — monte, compartilhe e risque sua lista de compras. API Django/DRF + front Next.js, da Primeira Classe.
```

Topics:

```
django, djangorestframework, nextjs, react, typescript, jwt, lista-de-compras
```

## Como aplicar e commitar

Na raiz do repositório, depois de extrair o zip sobrescrevendo:

```powershell
# 1. Apagar as sobras (comandos da seção acima)

# 2. Conferir que os arquivos antes ignorados agora aparecem
git status --short
#    Esperado ver, entre outros:
#    ?? frontend/src/lib/
#    ?? frontend/.env.example
#    ?? README.md
#    ?? backend/core/migrations/0001_initial.py

# 3. Adicionar tudo e commitar
git add -A
git commit -m "correção do repositório: lib do front, migration inicial e READMEs do Lista Feita"
git push
```

Se `frontend/src/lib/` não aparecer no `git status`, confira com
`git check-ignore -v frontend/src/lib/api.ts` — com o `.gitignore`
corrigido, ele não deve retornar nada.

## Como validar (clone limpo simulado)

```powershell
# Back-end
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py criar_categorias
python manage.py criar_unidades_de_medida
python manage.py criar_produtos
python manage.py test core        # 88 testes, sem warning staticfiles
python manage.py runserver

# Front-end (outro terminal)
cd frontend
npm install
Copy-Item .env.example .env.local
npm run build
npm run dev                       # http://localhost:3000
```

Para o login com Google funcionar, o `GOOGLE_CLIENT_ID` do
`backend/.env` e o `NEXT_PUBLIC_GOOGLE_CLIENT_ID` do
`frontend/.env.local` precisam ser o mesmo ID (OAuth 2.0, Aplicativo da
Web, no Google Cloud Console). Sem ele, o botão some no front e o
endpoint responde 503 — o resto funciona normalmente.

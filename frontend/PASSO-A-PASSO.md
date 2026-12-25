# Lista Feita — front-end Next.js: passo a passo

Kit com a identidade aprovada (logo, favicon, cores, fontes) e todas as telas
do fluxo: cadastro, login (e-mail e Google), minhas listas, nova lista
(categorias → produtos → quantidades/unidades), comprar riscando item a item,
editar, duplicar, apagar, compartilhar por link, perfil e trocar senha.

Pré-requisitos: Node.js LTS instalado (nodejs.org) e o back-end Django com os
pacotes anteriores aplicados (auth, listas, catálogo, testes).

## 1. Criar o projeto Next.js

No PowerShell ou no terminal do VS Code, na pasta onde o projeto vai morar:

```powershell
npx create-next-app@latest lista-feita
```

Responda assim às perguntas (Enter confirma):

- TypeScript: **Yes**
- ESLint: **Yes**
- Tailwind CSS: **No** (o kit usa CSS próprio com os tokens da identidade)
- `src/` directory: **Yes**
- App Router: **Yes**
- Turbopack: tanto faz (Yes)
- Import alias `@/*`: **Yes** (padrão)

## 2. Instalar os ícones

```powershell
cd lista-feita
npm install lucide-react
```

## 3. Copiar o kit por cima

Extraia `lista-feita-frontend-kit.zip` **dentro** da pasta `lista-feita`,
sobrescrevendo os arquivos quando o Windows perguntar. O zip já vem na
estrutura certa:

- `public/` — favicon, logo (claro/escuro/mono), símbolo, ícones PWA, OG, manifest
- `src/app/` — layout com fontes e metadata, `globals.css` com os tokens e as telas
- `src/components/` — Logo, cabeçalho, card de lista, item, montador de lista, botão Google
- `src/lib/` — cliente da API (`api.ts`) e ícones das categorias
- `.env.example`, `IDENTIDADE.md` (guia) e este passo a passo

Pode apagar os SVGs de exemplo que o create-next-app deixou em `public/`
(`next.svg`, `vercel.svg`, `globe.svg`, `window.svg`, `file.svg`) e o
`src/app/page.module.css` — o kit não usa nenhum deles. O `src/app/favicon.ico`
do create-next-app também pode sair: o favicon do kit está em `public/`.

## 4. Criar o .env.local

Na raiz do projeto, copie `.env.example` para `.env.local`:

```powershell
Copy-Item .env.example .env.local
```

O padrão já aponta para o Django local (`http://localhost:8000/api`).
Se for usar login com Google, preencha `NEXT_PUBLIC_GOOGLE_CLIENT_ID` com o
**mesmo** ID do `.env` do back-end (passo 7). Sem ele, o botão do Google
simplesmente não aparece.

## 5. Subir o back-end (outro terminal)

Na pasta do repositório Django, com o ambiente virtual ativo:

```powershell
pip install -r requirements.txt
python manage.py migrate
python manage.py criar_categorias
python manage.py criar_unidades_de_medida
python manage.py criar_produtos
python manage.py runserver
```

Os três comandos de carga são idempotentes: rodar de novo não duplica nada.
Deixe esse terminal aberto — a API fica em `http://localhost:8000/api/`.

## 6. Rodar o front-end

De volta ao terminal do `lista-feita`:

```powershell
npm run dev
```

Abra **http://localhost:3000**. O que você deve ver, na ordem:

1. Sem login, cai na tela **Entrar** (logo Lista Feita, fundo Papel).
2. **Criar conta** → cadastra e já entra em **Minhas listas** (vazia, com o símbolo).
3. **Nova lista** → título, chips das 17 categorias com ícone, produtos com
   quantidade e unidade, barra fixa embaixo com a contagem e **Salvar lista**.
4. Ao salvar, abre a lista: toque no círculo de cada item para **riscar o
   comprado**; a barra amarela de progresso avança.
5. **Editar** reabre o montador pré-preenchido; **Compartilhar** copia o link
   público (`/compartilhada/<token>`), que abre sem login, só leitura.
6. **Duplicar** cria a cópia com itens desmarcados; **Apagar** pede confirmação.
7. Ícone de perfil → **Meu perfil**: atualizar nome/telefone/nascimento e
   trocar a senha.
8. **Sair** invalida a sessão no servidor (logout com blacklist).

Para conferir o build de produção: `npm run build` e depois `npm start`.

## 7. Login com Google (se ainda não criou o client ID)

Resumo — o detalhe completo está no `README-PATCH.md` do pacote de autenticação:

1. console.cloud.google.com → criar projeto → **APIs e serviços → Credenciais**.
2. **Criar credenciais → ID do cliente OAuth → Aplicativo da Web**.
3. Origem JavaScript autorizada: `http://localhost:3000`
   (em produção, adicione o domínio do front).
4. Copie o **ID do cliente** e coloque nos dois lugares:
   `GOOGLE_CLIENT_ID` no `.env` do Django e `NEXT_PUBLIC_GOOGLE_CLIENT_ID`
   no `.env.local` do Next. Reinicie os dois servidores.

## Problemas comuns

- **"Não consegui falar com o servidor"**: o Django não está rodando, ou o
  `NEXT_PUBLIC_API_URL` está errado. Confira o terminal do `runserver`.
- **Tela sem estilo / fonte errada**: o `globals.css` ou o `layout.tsx` do kit
  não sobrescreveram os do create-next-app. Extraia o zip de novo por cima.
- **Botão do Google não aparece**: falta `NEXT_PUBLIC_GOOGLE_CLIENT_ID` no
  `.env.local` (e reiniciar o `npm run dev` depois de preencher).
- **Erro de CORS no console**: o back-end já está com CORS aberto em dev;
  em produção, restrinja para o domínio do front.

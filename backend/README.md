# Lista Feita — API (back-end)

> Parte do monorepo **Lista Feita** — visão geral, como rodar o conjunto e identidade visual no [README da raiz](../README.md).

Back-end do **Lista Feita** em **Django + Django REST Framework**, exclusivamente via API: o usuário se cadastra (ou entra com o Google), monta listas escolhendo produtos por categoria, define quantidade e unidade de cada item, edita, duplica, apaga e usa a função "comprar" para marcar o que já pegou. A lista também pode ser compartilhada por link.

Projeto da **Primeira Classe — Desenvolvimento de Sistemas**.

## Tecnologias

- Python 3
- Django 6.1
- Django REST Framework 3.18
- djangorestframework-simplejwt (autenticação JWT com blacklist e rotação de refresh)
- google-auth (validação do login com Google)
- django-cors-headers (CORS liberado para o front-end)
- django-filter
- Pillow (foto do usuário)
- python-dotenv (variáveis de ambiente)
- SQLite em desenvolvimento

## Fluxo da aplicação

1. O usuário se cadastra ou entra com a conta Google e faz login.
2. Consulta todas as listas de compras que fez.
3. Cria uma nova lista selecionando uma ou mais categorias e personalizando os produtos de cada categoria, com quantidade e unidade de medida de cada item; depois salva.
4. Nas minhas listas, pode editar (adicionar produtos, excluir item, alterar quantidades/unidades), apagar, duplicar e usar a função **comprar** (marcar cada item como comprado ou não), salvando as modificações ao final de cada procedimento.
5. Vê o próprio perfil, atualiza informações e troca a senha.

## Endpoints

Base: `/api/`. Todos exigem `Authorization: Bearer <access>`, exceto cadastro, login, Google, refresh e a lista compartilhada.

### Autenticação e perfil

| Método | Rota | Descrição |
| --- | --- | --- |
| POST | `/api/auth/cadastro/` | Cria a conta e já devolve usuário + access/refresh (201) |
| POST | `/api/auth/login/` | E-mail + senha; devolve usuário + access/refresh |
| POST | `/api/auth/logout/` | Revoga o refresh token (blacklist) |
| POST | `/api/auth/token/refresh/` | Renova o access (refresh com rotação) |
| POST | `/api/auth/google/` | Recebe `{id_token}` do front; cria a conta se não existir ou entra na existente |
| GET | `/api/auth/me/` | Meu perfil |
| PATCH | `/api/auth/me/` | Atualiza nome, telefone, data de nascimento e foto |
| POST | `/api/auth/trocar-senha/` | Troca a senha; conta Google sem senha pode definir uma |

Access de 60 minutos, refresh de 7 dias com rotação e blacklist.

### Catálogo

| Método | Rota | Descrição |
| --- | --- | --- |
| GET | `/api/categorias/` | Categorias na ordem de exibição |
| GET | `/api/categorias/{id}/produtos/` | Produtos ativos da categoria; `?search=texto` filtra pelo nome |
| GET | `/api/produtos/` | Produtos ativos; filtros `?categoria={id}` e `?search=texto` |
| GET | `/api/unidades-medida/` | Unidades de medida |

### Listas de compras

Somente as do próprio usuário — lista de outro usuário responde 404.

| Método | Rota | Descrição |
| --- | --- | --- |
| GET | `/api/listas/` | Minhas listas em resumo (paginado, 10 por página) |
| POST | `/api/listas/` | Cria com título + itens de uma vez; devolve a lista completa (201) |
| GET | `/api/listas/{id}/` | Detalhe com itens aninhados e contadores |
| PUT | `/api/listas/{id}/` | Edita; se vier `itens`, substitui o conjunto inteiro (salvar modificações) |
| PATCH | `/api/listas/{id}/` | Edição parcial; mesma regra para `itens` |
| DELETE | `/api/listas/{id}/` | Apaga a lista (204) |
| POST | `/api/listas/{id}/duplicar/` | Duplica com itens desmarcados; título opcional (201) |
| POST | `/api/listas/{id}/itens/{item_id}/comprar/` | Marca/desmarca um item (`{"comprado": true}` ou sem corpo para inverter) |
| POST | `/api/listas/{id}/comprar/` | Salva a tela de compras em lote: `{"itens": [{"item_id": 1, "comprado": true}]}` |
| GET | `/api/listas/compartilhada/{token}/` | Leitura pública pelo token de compartilhamento, sem login |

Exemplo de criação de lista:

```json
POST /api/listas/
{
  "titulo": "Feira da semana",
  "itens": [
    {"produto_id": 1, "quantidade": "2", "unidade_id": 2, "especificacao": "Desnatado"},
    {"produto_id": 5, "quantidade": "1.5", "unidade_id": 4}
  ]
}
```

Na edição com `itens`, o conjunto enviado substitui o atual (transação); sem `itens`, os itens são mantidos. Produto inativo não entra em item e a quantidade precisa ser maior que zero.

## Modelos

| Modelo | Descrição |
| --- | --- |
| `Usuario` | Usuário customizado (`AbstractUser`), login por **e-mail** (`USERNAME_FIELD = "email"`), com nome, telefone (salvo só com dígitos), data de nascimento, foto e matrícula. Username é gerado automaticamente a partir do e-mail. |
| `Categoria` | Categoria do catálogo (nome, slug, ícone, cor e ordem de exibição). |
| `UnidadeMedida` | Unidade de medida dos itens (nome e sigla — ex.: Quilo/kg, Caixa/cx). |
| `Produto` | Produto do catálogo, vinculado a uma categoria, com unidade padrão opcional e flag de ativo. Nome único dentro da categoria. |
| `ListaCompras` | Lista do usuário (UUID), com título, datas, flag de concluída e `token_compartilhamento` para acesso por link. Tem método `duplicar()` que copia a lista e os itens (desmarcados). |
| `ItemLista` | Item da lista: produto, quantidade decimal, unidade, especificação livre (ex.: "Desnatado", "Morango"), flag `comprado` e ordem. Ordenação por categoria → ordem → nome do produto. |

## Estrutura do projeto

```
backend/
├── setup/              # Configurações do Django (settings, urls, wsgi/asgi)
├── core/
│   ├── models/         # Um arquivo por modelo
│   ├── serializers/    # Serializers da API (um por modelo)
│   ├── views/          # auth.py, catalogo.py, listas.py, perfil.py
│   ├── urls.py         # Rotas da API (/api/...)
│   ├── admin/          # Registro no Django Admin (um por modelo)
│   ├── management/commands/  # Carga inicial (categorias, unidades e produtos)
│   ├── tests/          # Suíte automatizada (auth, catálogo, listas, perfil, models, commands)
│   └── utils/          # Helpers (telefone, campos)
├── requirements.txt
├── .env.example
└── manage.py
```

## Como rodar localmente

```bash
# 1. Clone o repositório
git clone https://github.com/primeiraclassedev/Lista-de-compras.git
cd Lista-de-compras/backend

# 2. Crie e ative o ambiente virtual
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure as variáveis de ambiente
cp .env.example .env            # ajuste SECRET_KEY, ALLOWED_HOSTS e GOOGLE_CLIENT_ID
                                # Windows: Copy-Item .env.example .env

# 5. Crie as tabelas (a migration inicial já vai no repositório)
python manage.py migrate

# 6. Carregue os dados iniciais (17 categorias, unidades de medida e o
#    catálogo com 590 produtos, nenhuma categoria vazia)
python manage.py criar_categorias
python manage.py criar_unidades_de_medida
python manage.py criar_produtos

# 7. Crie um usuário administrador
python manage.py createsuperuser

# 8. Suba o servidor
python manage.py runserver
```

Admin em `http://127.0.0.1:8000/admin/` e API em `http://127.0.0.1:8000/api/`.

Os três comandos de carga são idempotentes (rodar de novo não duplica).
`criar_produtos` também funciona sozinho num banco vazio, pois garante
categorias e unidades antes; com `--limpar`, remove produtos fora do
catálogo que não estejam em uso em nenhuma lista.

## Testes

Suíte automatizada com o test runner do Django — 88 testes, sem
dependência nova, rodando em ~1,3 s sobre banco de teste separado
(a validação do token do Google é mockada, não precisa de internet):

```bash
cd backend   # a partir da raiz do repositório
python manage.py test core                    # suíte inteira
python manage.py test core.tests.test_auth    # um arquivo
python manage.py test core -v 2               # nome de cada teste
```

Cobertura: autenticação (cadastro, login, logout, refresh com rotação e
login com Google), catálogo (categorias, produtos, busca e unidades),
listas (CRUD, duplicar, comprar item/lote, compartilhamento por token e
isolamento entre usuários), perfil e troca de senha, models (username
automático, telefone, idade, `duplicar()`) e os commands de carga
(idempotência, catálogo de 590 produtos sem categoria vazia e
`--limpar`).

## Variáveis de ambiente

| Variável | Descrição |
| --- | --- |
| `SECRET_KEY` | Chave secreta do Django |
| `DEBUG` | `True` em desenvolvimento |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por vírgula |
| `GOOGLE_CLIENT_ID` | ID do cliente OAuth 2.0 (Aplicativo da Web) do Google Cloud Console; o mesmo ID é usado no front. Sem ele, o login com Google responde 503 |

## Configurações relevantes

- Idioma `pt-br`, fuso `America/Fortaleza`.
- API somente JSON, paginação por página nas listas e autenticação JWT como padrão.
- CORS aberto (`CORS_ALLOW_ALL_ORIGINS = True`) para integração com o front-end.
- Arquivos estáticos em `/static/` e mídia em `/media/`.

## Próximos passos

- [x] Front-end (React/Next.js) consumindo a API, com identidade Lista Feita — ver [`../frontend/README.md`](../frontend/README.md)
- [x] Catálogo inicial de produtos via comando `criar_produtos` (590 produtos nas 17 categorias)
- [x] Testes automatizados no repositório (88 testes em `core/tests/`)
- [ ] Configuração de produção (PostgreSQL, `DEBUG=False`, hosts e CORS restritos)

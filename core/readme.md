# Lista de Compras — API

Back-end em **Django + Django REST Framework** de um aplicativo de lista de compras: o usuário monta listas a partir de um catálogo de produtos organizados por categoria, marca os itens conforme compra, duplica listas para reaproveitar e pode compartilhar uma lista por link (token).

Projeto da **Primeira Classe — Desenvolvimento de Sistemas**.

> **Estado atual:** base do projeto pronta — models, serializers, admin e comandos de carga inicial. As rotas da API (views/urls) ainda serão criadas; hoje só o `/admin/` está exposto.

## Tecnologias

- Python 3
- Django 6.1
- Django REST Framework 3.18
- django-cors-headers (CORS liberado para o front-end)
- django-filter
- Pillow (foto do usuário)
- python-dotenv (variáveis de ambiente)
- SQLite em desenvolvimento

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
Lista-de-compras/
├── setup/              # Configurações do Django (settings, urls, wsgi/asgi)
├── core/
│   ├── models/         # Um arquivo por modelo
│   ├── serializers/    # Serializers da API (um por modelo)
│   ├── admin/          # Registro no Django Admin (um por modelo)
│   ├── commands/       # Comandos de carga inicial (categorias e unidades)
│   └── utils/          # Helpers (telefone, campos)
├── requirements.txt
├── .env.example
└── manage.py
```

## Como rodar localmente

```bash
# 1. Clone o repositório
git clone https://github.com/primeiraclassedev/Lista-de-compras.git
cd Lista-de-compras

# 2. Crie e ative o ambiente virtual
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure as variáveis de ambiente
cp .env.example .env            # ajuste SECRET_KEY e ALLOWED_HOSTS

# 5. Crie as tabelas
python manage.py makemigrations
python manage.py migrate

# 6. Carregue os dados iniciais (17 categorias e as unidades de medida)
python manage.py criar_categorias
python manage.py criar_unidades_de_medida

# 7. Crie um usuário administrador
python manage.py createsuperuser

# 8. Suba o servidor
python manage.py runserver
```

Admin em `http://127.0.0.1:8000/admin/`.

## Variáveis de ambiente

| Variável | Descrição |
| --- | --- |
| `SECRET_KEY` | Chave secreta do Django |
| `DEBUG` | `True` em desenvolvimento |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por vírgula |

## Configurações relevantes

- Idioma `pt-br`, fuso `America/Fortaleza`.
- API somente JSON, paginação por página e permissão padrão `IsAuthenticatedOrReadOnly`.
- CORS aberto (`CORS_ALLOW_ALL_ORIGINS = True`) para integração com o front-end.
- Arquivos estáticos em `/static/` e mídia em `/media/`.

## Próximos passos

- [ ] Criar as views/viewsets e rotas da API (`/api/...`)
- [ ] Autenticação da API (token/JWT) para o app
- [ ] Endpoint público de lista compartilhada pelo `token_compartilhamento`
- [ ] Testes automatizados
- [ ] Configuração de produção (PostgreSQL, `DEBUG=False`, hosts e CORS restritos)

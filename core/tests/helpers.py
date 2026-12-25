"""Helpers compartilhados da suíte de testes.

Sem factory_boy nem dependência nova: só Django/DRF. Cada helper cria o
objeto com valores padrão únicos (contador) e aceita sobrescrever campos
por kwargs, para o teste declarar só o que importa para ele.
"""

import itertools
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from core.models.categoria import Categoria
from core.models.itemlista import ItemLista
from core.models.listacompras import ListaCompras
from core.models.produto import Produto
from core.models.unidademedida import UnidadeMedida

Usuario = get_user_model()

SENHA_FORTE = "SenhaForte!2026"
NOVA_SENHA_FORTE = "OutraSenha!2027"

_contador = itertools.count(1)


def _n():
    return next(_contador)


# Hasher rápido só nos testes: a suíte cria muitos usuários e o PBKDF2
# padrão deixaria tudo lento sem testar nada a mais.
_HASHER_RAPIDO = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@override_settings(PASSWORD_HASHERS=_HASHER_RAPIDO)
class BaseTestCase(TestCase):
    """TestCase de model/command com hasher rápido."""


@override_settings(PASSWORD_HASHERS=_HASHER_RAPIDO)
class BaseAPITestCase(APITestCase):
    """APITestCase com hasher rápido e atalho de autenticação JWT."""

    def autenticar(self, usuario):
        refresh = RefreshToken.for_user(usuario)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
        return refresh


def criar_usuario(email=None, senha=SENHA_FORTE, **kwargs):
    n = _n()
    kwargs.setdefault("nome", f"Usuário Teste {n}")
    usuario = Usuario(email=email or f"usuario{n}@exemplo.com", **kwargs)
    if senha is None:
        usuario.set_unusable_password()
    else:
        usuario.set_password(senha)
    usuario.save()
    return usuario


def criar_categoria(nome=None, **kwargs):
    n = _n()
    nome = nome or f"Categoria {n}"
    kwargs.setdefault("slug", f"categoria-{n}")
    kwargs.setdefault("ordem", n)
    return Categoria.objects.create(nome=nome, **kwargs)


def criar_unidade(nome=None, sigla=None, **kwargs):
    n = _n()
    return UnidadeMedida.objects.create(
        nome=nome or f"Unidade {n}", sigla=sigla or f"u{n}", **kwargs
    )


def criar_produto(nome=None, categoria=None, unidade_padrao=None, **kwargs):
    n = _n()
    return Produto.objects.create(
        nome=nome or f"Produto {n}",
        categoria=categoria or criar_categoria(),
        unidade_padrao=unidade_padrao,
        **kwargs,
    )


def criar_lista(usuario=None, titulo=None, itens=(), **kwargs):
    """Cria uma lista; `itens` é uma sequência de dicts de ItemLista.

    Cada dict pode trazer produto/unidade prontos; sem eles, cria um
    produto e uma unidade novos para o item.
    """
    n = _n()
    lista = ListaCompras.objects.create(
        usuario=usuario or criar_usuario(),
        titulo=titulo or f"Lista {n}",
        **kwargs,
    )
    for dados in itens:
        dados = dict(dados)
        dados.setdefault("produto", criar_produto())
        dados.setdefault("unidade", criar_unidade())
        dados.setdefault("quantidade", Decimal("1"))
        ItemLista.objects.create(lista=lista, **dados)
    return lista

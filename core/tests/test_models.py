"""Testes dos models: usuário, categoria, produto e lista."""

from datetime import date
from unittest.mock import patch
from decimal import Decimal

from django.db import IntegrityError, transaction

from core.models.categoria import Categoria
from core.models.produto import Produto
from core.models.usuarios import Usuario

from .helpers import (
    BaseTestCase,
    criar_categoria,
    criar_lista,
    criar_produto,
    criar_unidade,
    criar_usuario,
)


class UsuarioModelTests(BaseTestCase):
    def test_username_gerado_automaticamente_do_email(self):
        usuario = criar_usuario(email="maria.silva@exemplo.com")
        self.assertTrue(usuario.username.startswith("maria.silva"))
        # Sufixo numérico para não colidir.
        self.assertTrue(usuario.username[len("maria.silva"):].isdigit())

    def test_usernames_unicos_para_mesmo_prefixo(self):
        um = criar_usuario(email="maria@exemplo.com")
        dois = criar_usuario(email="maria@outro.com")
        self.assertNotEqual(um.username, dois.username)

    def test_telefone_salvo_so_com_digitos(self):
        usuario = criar_usuario(telefone="(86) 99999-1234")
        usuario.refresh_from_db()
        self.assertEqual(usuario.telefone, "86999991234")
        self.assertEqual(usuario.telefone_formatado, "(86) 99999-1234")

    def test_telefone_fixo_formatado(self):
        usuario = criar_usuario(telefone="8632221234")
        self.assertEqual(usuario.telefone_formatado, "(86) 3222-1234")

    def test_primeiro_nome(self):
        self.assertEqual(criar_usuario(nome="Maria Clara Silva").primeiro_nome, "Maria")
        self.assertEqual(criar_usuario(nome="").primeiro_nome, "")
        self.assertEqual(criar_usuario(nome=None).primeiro_nome, "")

    def test_idade(self):
        # Data fixa para o teste não depender do dia em que roda.
        class DataFixa(date):
            @classmethod
            def today(cls):
                return cls(2026, 12, 25)

        with patch("core.models.usuarios.date", DataFixa):
            # Aniversário hoje: já completou.
            self.assertEqual(
                criar_usuario(data_nascimento=date(1996, 12, 25)).idade, 30
            )
            # Aniversário amanhã: ainda não completou.
            self.assertEqual(
                criar_usuario(data_nascimento=date(1996, 12, 26)).idade, 29
            )
            self.assertIsNone(criar_usuario(data_nascimento=None).idade)

    def test_login_e_por_email(self):
        self.assertEqual(Usuario.USERNAME_FIELD, "email")


class CategoriaProdutoModelTests(BaseTestCase):
    def test_categorias_ordenadas_por_ordem_e_nome(self):
        criar_categoria(nome="Zulu", slug="zulu", ordem=2)
        criar_categoria(nome="Alfa", slug="alfa", ordem=1)
        criar_categoria(nome="Beta", slug="beta", ordem=1)
        nomes = list(Categoria.objects.values_list("nome", flat=True))
        self.assertEqual(nomes, ["Alfa", "Beta", "Zulu"])

    def test_produto_nome_unico_na_categoria(self):
        categoria = criar_categoria()
        criar_produto(nome="Arroz", categoria=categoria)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                criar_produto(nome="Arroz", categoria=categoria)

    def test_mesmo_nome_em_categorias_diferentes_e_permitido(self):
        criar_produto(nome="Arroz", categoria=criar_categoria())
        criar_produto(nome="Arroz", categoria=criar_categoria())
        self.assertEqual(Produto.objects.filter(nome="Arroz").count(), 2)


class ListaComprasModelTests(BaseTestCase):
    def test_duplicar_copia_itens_desmarcados_e_novo_token(self):
        usuario = criar_usuario()
        kg = criar_unidade(nome="Quilo", sigla="kg")
        arroz = criar_produto(nome="Arroz")
        lista = criar_lista(
            usuario=usuario,
            titulo="Mensal",
            concluida=True,
            itens=[
                {
                    "produto": arroz,
                    "unidade": kg,
                    "quantidade": Decimal("5"),
                    "especificacao": "Tipo 1",
                    "comprado": True,
                    "ordem": 3,
                }
            ],
        )

        copia = lista.duplicar()

        self.assertEqual(copia.titulo, "Mensal (Cópia)")
        self.assertEqual(copia.usuario, usuario)
        self.assertFalse(copia.concluida)
        self.assertNotEqual(copia.id, lista.id)
        self.assertNotEqual(copia.token_compartilhamento, lista.token_compartilhamento)
        item = copia.itens.get()
        self.assertEqual(item.produto, arroz)
        self.assertEqual(item.quantidade, Decimal("5.00"))
        self.assertEqual(item.especificacao, "Tipo 1")
        self.assertEqual(item.ordem, 3)
        self.assertFalse(item.comprado)
        # A original não é alterada.
        self.assertTrue(lista.itens.get().comprado)

    def test_duplicar_com_novo_titulo(self):
        lista = criar_lista(titulo="Mensal")
        self.assertEqual(lista.duplicar(novo_titulo="Janeiro").titulo, "Janeiro")

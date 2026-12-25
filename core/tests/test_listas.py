"""Testes das listas de compras: CRUD, duplicar, comprar e compartilhar."""

import uuid
from decimal import Decimal

from rest_framework import status

from core.models.listacompras import ListaCompras

from .helpers import (
    BaseAPITestCase,
    criar_categoria,
    criar_lista,
    criar_produto,
    criar_unidade,
    criar_usuario,
)

LISTAS = "/api/listas/"


class ListasTests(BaseAPITestCase):
    def setUp(self):
        self.usuario = criar_usuario(email="dono@exemplo.com")
        self.outro = criar_usuario(email="outro@exemplo.com")
        self.autenticar(self.usuario)
        self.categoria = criar_categoria()
        self.kg = criar_unidade(nome="Quilo", sigla="kg")
        self.un = criar_unidade(nome="Unidade", sigla="un")
        self.arroz = criar_produto(nome="Arroz", categoria=self.categoria)
        self.leite = criar_produto(nome="Leite", categoria=self.categoria)
        self.inativo = criar_produto(
            nome="Fora de linha", categoria=self.categoria, ativo=False
        )

    def _criar_via_api(self, **sobrescrever):
        corpo = {
            "titulo": "Feira da semana",
            "itens": [
                {
                    "produto_id": self.arroz.id,
                    "quantidade": "2",
                    "unidade_id": self.kg.id,
                    "especificacao": "Tipo 1",
                },
                {"produto_id": self.leite.id, "quantidade": "6", "unidade_id": self.un.id},
            ],
        }
        corpo.update(sobrescrever)
        return self.client.post(LISTAS, corpo, format="json")

    # -- criar ---------------------------------------------------------

    def test_criar_lista_com_itens(self):
        resposta = self._criar_via_api()
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data["titulo"], "Feira da semana")
        self.assertEqual(resposta.data["total_itens"], 2)
        self.assertEqual(resposta.data["itens_comprados"], 0)
        itens = {i["produto"]["nome"]: i for i in resposta.data["itens"]}
        self.assertEqual(Decimal(itens["Arroz"]["quantidade"]), Decimal("2.00"))
        self.assertEqual(itens["Arroz"]["unidade"]["sigla"], "kg")
        self.assertEqual(itens["Arroz"]["especificacao"], "Tipo 1")
        lista = ListaCompras.objects.get(id=resposta.data["id"])
        self.assertEqual(lista.usuario, self.usuario)
        self.assertEqual(lista.itens.count(), 2)

    def test_criar_lista_sem_itens(self):
        resposta = self.client.post(LISTAS, {"titulo": "Vazia"}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data["total_itens"], 0)

    def test_criar_lista_sem_titulo_retorna_400(self):
        resposta = self.client.post(LISTAS, {"itens": []}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(ListaCompras.objects.count(), 0)

    def test_criar_com_produto_inativo_retorna_400_e_nao_salva(self):
        resposta = self._criar_via_api(
            itens=[{"produto_id": self.inativo.id, "unidade_id": self.un.id}]
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(ListaCompras.objects.count(), 0)

    def test_criar_com_quantidade_zero_ou_negativa_retorna_400(self):
        for quantidade in ("0", "-1"):
            with self.subTest(quantidade=quantidade):
                resposta = self._criar_via_api(
                    itens=[
                        {
                            "produto_id": self.arroz.id,
                            "quantidade": quantidade,
                            "unidade_id": self.kg.id,
                        }
                    ]
                )
                self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(ListaCompras.objects.count(), 0)

    # -- consultar -----------------------------------------------------

    def test_listar_so_as_minhas_listas_com_contadores(self):
        minha = criar_lista(
            usuario=self.usuario,
            titulo="Minha",
            itens=[
                {"produto": self.arroz, "unidade": self.kg, "comprado": True},
                {"produto": self.leite, "unidade": self.un},
            ],
        )
        criar_lista(usuario=self.outro, titulo="Do outro")

        resposta = self.client.get(LISTAS)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        resultados = resposta.data["results"]
        self.assertEqual(len(resultados), 1)
        self.assertEqual(resultados[0]["id"], str(minha.id))
        self.assertEqual(resultados[0]["total_itens"], 2)
        self.assertEqual(resultados[0]["itens_comprados"], 1)

    def test_detalhe_da_minha_lista(self):
        lista = criar_lista(
            usuario=self.usuario,
            itens=[{"produto": self.arroz, "unidade": self.kg}],
        )
        resposta = self.client.get(f"{LISTAS}{lista.id}/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["total_itens"], 1)
        self.assertEqual(resposta.data["itens"][0]["produto"]["nome"], "Arroz")

    def test_lista_alheia_retorna_404_em_tudo(self):
        alheia = criar_lista(
            usuario=self.outro,
            itens=[{"produto": self.arroz, "unidade": self.kg}],
        )
        item_id = alheia.itens.get().id
        chamadas = [
            ("get", f"{LISTAS}{alheia.id}/", None),
            ("put", f"{LISTAS}{alheia.id}/", {"titulo": "Invadida"}),
            ("patch", f"{LISTAS}{alheia.id}/", {"titulo": "Invadida"}),
            ("delete", f"{LISTAS}{alheia.id}/", None),
            ("post", f"{LISTAS}{alheia.id}/duplicar/", {}),
            ("post", f"{LISTAS}{alheia.id}/comprar/", {"itens": []}),
            ("post", f"{LISTAS}{alheia.id}/itens/{item_id}/comprar/", {}),
        ]
        for metodo, url, corpo in chamadas:
            with self.subTest(metodo=metodo, url=url):
                resposta = getattr(self.client, metodo)(url, corpo, format="json")
                self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)
        alheia.refresh_from_db()
        self.assertNotEqual(alheia.titulo, "Invadida")

    def test_listas_sem_login_retorna_401(self):
        self.client.credentials()
        self.assertEqual(self.client.get(LISTAS).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            self.client.post(LISTAS, {"titulo": "X"}, format="json").status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    # -- editar / apagar -----------------------------------------------

    def test_editar_substitui_itens(self):
        lista = criar_lista(
            usuario=self.usuario,
            titulo="Antes",
            itens=[{"produto": self.arroz, "unidade": self.kg, "comprado": True}],
        )
        resposta = self.client.put(
            f"{LISTAS}{lista.id}/",
            {
                "titulo": "Depois",
                "itens": [
                    {
                        "produto_id": self.leite.id,
                        "quantidade": "3",
                        "unidade_id": self.un.id,
                        "comprado": True,
                    }
                ],
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["titulo"], "Depois")
        self.assertEqual(resposta.data["total_itens"], 1)
        self.assertEqual(resposta.data["itens_comprados"], 1)
        self.assertEqual(resposta.data["itens"][0]["produto"]["nome"], "Leite")
        lista.refresh_from_db()
        self.assertEqual([i.produto.nome for i in lista.itens.all()], ["Leite"])

    def test_editar_sem_itens_mantem_os_atuais(self):
        lista = criar_lista(
            usuario=self.usuario,
            itens=[{"produto": self.arroz, "unidade": self.kg}],
        )
        resposta = self.client.patch(
            f"{LISTAS}{lista.id}/", {"concluida": True}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertTrue(resposta.data["concluida"])
        self.assertEqual(resposta.data["total_itens"], 1)

    def test_editar_com_itens_vazios_limpa_a_lista(self):
        lista = criar_lista(
            usuario=self.usuario,
            itens=[{"produto": self.arroz, "unidade": self.kg}],
        )
        resposta = self.client.patch(
            f"{LISTAS}{lista.id}/", {"itens": []}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["total_itens"], 0)

    def test_apagar_lista(self):
        lista = criar_lista(usuario=self.usuario)
        resposta = self.client.delete(f"{LISTAS}{lista.id}/")
        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(ListaCompras.objects.filter(id=lista.id).exists())

    # -- duplicar --------------------------------------------------------

    def test_duplicar_copia_itens_desmarcados(self):
        lista = criar_lista(
            usuario=self.usuario,
            titulo="Mensal",
            itens=[
                {"produto": self.arroz, "unidade": self.kg, "comprado": True},
                {"produto": self.leite, "unidade": self.un, "comprado": True},
            ],
        )
        resposta = self.client.post(f"{LISTAS}{lista.id}/duplicar/", {}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data["titulo"], "Mensal (Cópia)")
        self.assertEqual(resposta.data["total_itens"], 2)
        self.assertEqual(resposta.data["itens_comprados"], 0)
        self.assertNotEqual(resposta.data["id"], str(lista.id))
        self.assertNotEqual(
            resposta.data["token_compartilhamento"], str(lista.token_compartilhamento)
        )

    def test_duplicar_com_titulo_personalizado(self):
        lista = criar_lista(usuario=self.usuario, titulo="Mensal")
        resposta = self.client.post(
            f"{LISTAS}{lista.id}/duplicar/", {"titulo": "Mensal de janeiro"}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data["titulo"], "Mensal de janeiro")

    # -- comprar ---------------------------------------------------------

    def _lista_com_dois_itens(self):
        return criar_lista(
            usuario=self.usuario,
            itens=[
                {"produto": self.arroz, "unidade": self.kg},
                {"produto": self.leite, "unidade": self.un},
            ],
        )

    def test_comprar_item_define_estado(self):
        lista = self._lista_com_dois_itens()
        item = lista.itens.get(produto=self.arroz)
        url = f"{LISTAS}{lista.id}/itens/{item.id}/comprar/"

        resposta = self.client.post(url, {"comprado": True}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertTrue(resposta.data["comprado"])
        item.refresh_from_db()
        self.assertTrue(item.comprado)

        resposta = self.client.post(url, {"comprado": False}, format="json")
        self.assertFalse(resposta.data["comprado"])

    def test_comprar_item_sem_corpo_inverte(self):
        lista = self._lista_com_dois_itens()
        item = lista.itens.get(produto=self.arroz)
        url = f"{LISTAS}{lista.id}/itens/{item.id}/comprar/"

        self.assertTrue(self.client.post(url, {}, format="json").data["comprado"])
        self.assertFalse(self.client.post(url, {}, format="json").data["comprado"])

    def test_comprar_item_com_valor_invalido_retorna_400(self):
        lista = self._lista_com_dois_itens()
        item = lista.itens.get(produto=self.arroz)
        resposta = self.client.post(
            f"{LISTAS}{lista.id}/itens/{item.id}/comprar/",
            {"comprado": "sim"},
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_comprar_item_de_outra_lista_retorna_404(self):
        lista = self._lista_com_dois_itens()
        outra = criar_lista(
            usuario=self.usuario,
            itens=[{"produto": self.arroz, "unidade": self.kg}],
        )
        item_alheio = outra.itens.get()
        resposta = self.client.post(
            f"{LISTAS}{lista.id}/itens/{item_alheio.id}/comprar/", {}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_comprar_em_lote(self):
        lista = self._lista_com_dois_itens()
        itens = list(lista.itens.all())
        resposta = self.client.post(
            f"{LISTAS}{lista.id}/comprar/",
            {
                "itens": [
                    {"item_id": itens[0].id, "comprado": True},
                    {"item_id": itens[1].id, "comprado": True},
                ]
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["itens_comprados"], 2)
        self.assertEqual(resposta.data["total_itens"], 2)

    def test_comprar_em_lote_com_item_fora_da_lista_retorna_400(self):
        lista = self._lista_com_dois_itens()
        outra = criar_lista(
            usuario=self.usuario,
            itens=[{"produto": self.arroz, "unidade": self.kg}],
        )
        resposta = self.client.post(
            f"{LISTAS}{lista.id}/comprar/",
            {"itens": [{"item_id": outra.itens.get().id, "comprado": True}]},
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        # Nada foi marcado: a validação acontece antes de gravar.
        self.assertEqual(lista.itens.filter(comprado=True).count(), 0)

    # -- compartilhada ---------------------------------------------------

    def test_compartilhada_por_token_sem_login(self):
        lista = criar_lista(
            usuario=self.usuario,
            titulo="Compartilhada",
            itens=[{"produto": self.arroz, "unidade": self.kg}],
        )
        self.client.credentials()
        resposta = self.client.get(
            f"{LISTAS}compartilhada/{lista.token_compartilhamento}/"
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["titulo"], "Compartilhada")
        self.assertEqual(resposta.data["total_itens"], 1)

    def test_compartilhada_token_invalido_retorna_404(self):
        self.client.credentials()
        resposta = self.client.get(f"{LISTAS}compartilhada/{uuid.uuid4()}/")
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

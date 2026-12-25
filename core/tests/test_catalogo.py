"""Testes do catálogo: categorias, produtos e unidades de medida."""

from rest_framework import status

from .helpers import (
    BaseAPITestCase,
    criar_categoria,
    criar_produto,
    criar_unidade,
    criar_usuario,
)


class CatalogoTests(BaseAPITestCase):
    def setUp(self):
        self.usuario = criar_usuario()
        self.autenticar(self.usuario)
        self.mercado = criar_categoria(nome="Supermercado", slug="supermercado", ordem=1)
        self.hortifruti = criar_categoria(nome="Hortifruti", slug="hortifruti", ordem=2)
        self.kg = criar_unidade(nome="Quilo", sigla="kg")
        self.arroz = criar_produto(
            nome="Arroz branco", categoria=self.mercado, unidade_padrao=self.kg
        )
        self.feijao = criar_produto(nome="Feijão carioca", categoria=self.mercado)
        self.inativo = criar_produto(
            nome="Produto fora de linha", categoria=self.mercado, ativo=False
        )
        self.banana = criar_produto(nome="Banana prata", categoria=self.hortifruti)

    def test_categorias_na_ordem_de_exibicao(self):
        # Criada depois, mas com ordem menor: vem primeiro.
        criar_categoria(nome="Açougue", slug="acougue", ordem=0)
        resposta = self.client.get("/api/categorias/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        nomes = [c["nome"] for c in resposta.data]
        self.assertEqual(nomes, ["Açougue", "Supermercado", "Hortifruti"])

    def test_produtos_da_categoria_so_ativos(self):
        resposta = self.client.get(f"/api/categorias/{self.mercado.id}/produtos/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        nomes = [p["nome"] for p in resposta.data]
        self.assertEqual(nomes, ["Arroz branco", "Feijão carioca"])
        arroz = resposta.data[0]
        self.assertEqual(arroz["categoria"]["slug"], "supermercado")
        self.assertEqual(arroz["unidade_padrao"]["sigla"], "kg")

    def test_produtos_da_categoria_com_busca(self):
        resposta = self.client.get(
            f"/api/categorias/{self.mercado.id}/produtos/", {"search": "feij"}
        )
        self.assertEqual([p["nome"] for p in resposta.data], ["Feijão carioca"])

    def test_categoria_inexistente_retorna_404(self):
        resposta = self.client.get("/api/categorias/999999/produtos/")
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_produtos_filtro_por_categoria(self):
        resposta = self.client.get("/api/produtos/", {"categoria": self.hortifruti.id})
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual([p["nome"] for p in resposta.data], ["Banana prata"])

    def test_produtos_busca_por_nome_sem_acento_de_caixa(self):
        resposta = self.client.get("/api/produtos/", {"search": "BANANA"})
        self.assertEqual([p["nome"] for p in resposta.data], ["Banana prata"])

    def test_produtos_sem_filtro_traz_todos_ativos(self):
        resposta = self.client.get("/api/produtos/")
        nomes = {p["nome"] for p in resposta.data}
        self.assertEqual(nomes, {"Arroz branco", "Feijão carioca", "Banana prata"})

    def test_produtos_categoria_nao_numerica_retorna_400(self):
        resposta = self.client.get("/api/produtos/", {"categoria": "abc"})
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unidades_de_medida(self):
        criar_unidade(nome="Caixa", sigla="cx")
        resposta = self.client.get("/api/unidades-medida/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        siglas = [u["sigla"] for u in resposta.data]
        # Ordenação do model: por nome (Caixa antes de Quilo).
        self.assertEqual(siglas, ["cx", "kg"])


class CatalogoSemAutenticacaoTests(BaseAPITestCase):
    def test_catalogo_exige_login(self):
        for url in (
            "/api/categorias/",
            "/api/categorias/1/produtos/",
            "/api/produtos/",
            "/api/unidades-medida/",
        ):
            with self.subTest(url=url):
                resposta = self.client.get(url)
                self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)

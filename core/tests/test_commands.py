"""Testes dos commands de carga inicial do catálogo.

O catálogo completo (590 produtos) é carregado uma vez por classe em
``setUpTestData``; cada teste roda dentro de uma transação que volta ao
estado carregado, então a idempotência e o ``--limpar`` são testados
sobre a carga real sem recarregar tudo a cada teste.
"""

from io import StringIO

from django.core.management import call_command
from django.db.models import Count

from core.models.categoria import Categoria
from core.models.produto import Produto
from core.models.unidademedida import UnidadeMedida

from .helpers import BaseTestCase, criar_lista, criar_produto, criar_usuario


def rodar(comando, **opcoes):
    saida = StringIO()
    call_command(comando, stdout=saida, **opcoes)
    return saida.getvalue()


class CriarCategoriasTests(BaseTestCase):
    def test_cria_as_17_categorias_com_slug(self):
        rodar("criar_categorias")
        self.assertEqual(Categoria.objects.count(), 17)
        slugs = set(Categoria.objects.values_list("slug", flat=True))
        self.assertIn("supermercado", slugs)
        self.assertIn("hortifruti", slugs)
        self.assertIn("acougue", slugs)
        # Ordem de exibição 1..17, sem repetir.
        ordens = sorted(Categoria.objects.values_list("ordem", flat=True))
        self.assertEqual(ordens, list(range(1, 18)))

    def test_idempotente(self):
        rodar("criar_categorias")
        saida = rodar("criar_categorias")
        self.assertEqual(Categoria.objects.count(), 17)
        self.assertIn("Criadas: 0", saida)


class CriarUnidadesTests(BaseTestCase):
    def test_cria_unidades_com_siglas(self):
        rodar("criar_unidades_de_medida")
        self.assertEqual(UnidadeMedida.objects.count(), 20)
        siglas = set(UnidadeMedida.objects.values_list("sigla", flat=True))
        self.assertTrue({"un", "kg", "L", "dz", "gf", "mç"} <= siglas)

    def test_idempotente(self):
        rodar("criar_unidades_de_medida")
        saida = rodar("criar_unidades_de_medida")
        self.assertEqual(UnidadeMedida.objects.count(), 20)
        self.assertIn("Criadas: 0", saida)


class CriarProdutosTests(BaseTestCase):
    @classmethod
    def setUpTestData(cls):
        # Sozinho, sem rodar os outros dois antes: ele garante as
        # dependências (categorias e unidades) chamando os commands.
        rodar("criar_produtos")

    def test_catalogo_completo_nenhuma_categoria_vazia(self):
        self.assertEqual(Categoria.objects.count(), 17)
        self.assertEqual(Produto.objects.count(), 590)
        vazias = (
            Categoria.objects.annotate(total=Count("produtos"))
            .filter(total=0)
            .values_list("nome", flat=True)
        )
        self.assertEqual(list(vazias), [])

    def test_todo_produto_tem_unidade_padrao_e_esta_ativo(self):
        self.assertFalse(Produto.objects.filter(unidade_padrao__isnull=True).exists())
        self.assertFalse(Produto.objects.filter(ativo=False).exists())

    def test_idempotente_segunda_rodada_cria_zero(self):
        saida = rodar("criar_produtos")
        self.assertEqual(Produto.objects.count(), 590)
        self.assertIn("Criados: 0", saida)

    def test_corrige_unidade_padrao_e_reativa_produto(self):
        arroz = Produto.objects.get(nome="Arroz branco")
        outra = UnidadeMedida.objects.get(sigla="cx")
        arroz.unidade_padrao = outra
        arroz.ativo = False
        arroz.save(update_fields=["unidade_padrao", "ativo"])

        rodar("criar_produtos")

        arroz.refresh_from_db()
        self.assertEqual(arroz.unidade_padrao.sigla, "kg")
        self.assertTrue(arroz.ativo)

    def test_limpar_remove_fora_do_catalogo_sem_uso(self):
        categoria = Categoria.objects.get(slug="supermercado")
        criar_produto(nome="Produto avulso", categoria=categoria)
        self.assertEqual(Produto.objects.count(), 591)

        rodar("criar_produtos", limpar=True)

        self.assertEqual(Produto.objects.count(), 590)
        self.assertFalse(Produto.objects.filter(nome="Produto avulso").exists())

    def test_limpar_mantem_produto_em_uso_em_lista(self):
        categoria = Categoria.objects.get(slug="supermercado")
        unidade = UnidadeMedida.objects.get(sigla="un")
        avulso = criar_produto(nome="Produto em uso", categoria=categoria)
        criar_lista(
            usuario=criar_usuario(),
            itens=[{"produto": avulso, "unidade": unidade}],
        )

        saida = rodar("criar_produtos", limpar=True)

        self.assertTrue(Produto.objects.filter(nome="Produto em uso").exists())
        self.assertIn("mantido(s) por estar(em) em uso", saida)

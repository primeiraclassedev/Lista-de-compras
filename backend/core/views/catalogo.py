"""Views de leitura do catálogo: categorias, produtos e unidades de medida.

É o que alimenta a tela de montar a lista: o usuário escolhe uma ou mais
categorias e, dentro de cada uma, os produtos que quer incluir.
"""

from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from ..models.categoria import Categoria
from ..models.produto import Produto
from ..models.unidademedida import UnidadeMedida
from ..serializers.categoria import CategoriaSerializer
from ..serializers.produto import ProdutoSerializer
from ..serializers.unidademedida import UnidadeMedidaSerializer


def _produtos_ativos(request, categoria_id=None):
    """Produtos ativos, com filtro opcional por categoria e busca por nome."""
    produtos = (
        Produto.objects.filter(ativo=True)
        .select_related("categoria", "unidade_padrao")
        .order_by("categoria__ordem", "nome")
    )
    if categoria_id is not None:
        produtos = produtos.filter(categoria_id=categoria_id)
    busca = (request.query_params.get("search") or "").strip()
    if busca:
        produtos = produtos.filter(nome__icontains=busca)
    return produtos


class CategoriaListView(APIView):
    """GET /api/categorias/ — todas as categorias, na ordem de exibição."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        categorias = Categoria.objects.all()  # ordering do model: ordem, nome
        return Response(CategoriaSerializer(categorias, many=True).data)


class CategoriaProdutosView(APIView):
    """GET /api/categorias/{id}/produtos/ — produtos ativos da categoria.

    Aceita ?search=texto para filtrar pelo nome do produto.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        categoria = get_object_or_404(Categoria, pk=pk)
        produtos = _produtos_ativos(request, categoria_id=categoria.pk)
        return Response(ProdutoSerializer(produtos, many=True).data)


class ProdutoListView(APIView):
    """GET /api/produtos/ — produtos ativos do catálogo.

    Filtros opcionais: ?categoria={id} e ?search=texto.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        categoria_id = request.query_params.get("categoria")
        if categoria_id:
            if not categoria_id.isdigit():
                return Response(
                    {"categoria": "Informe o id numérico da categoria."},
                    status=400,
                )
            categoria_id = int(categoria_id)
        produtos = _produtos_ativos(request, categoria_id=categoria_id)
        return Response(ProdutoSerializer(produtos, many=True).data)


class UnidadeMedidaListView(APIView):
    """GET /api/unidades-medida/ — unidades para montar os itens da lista."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        unidades = UnidadeMedida.objects.all()  # ordering do model: nome
        return Response(UnidadeMedidaSerializer(unidades, many=True).data)

from rest_framework import serializers

from .categoria import CategoriaSerializer
from .unidademedida import UnidadeMedidaSerializer

from ..models.produto import Produto
from ..models.categoria import Categoria
from ..models.unidademedida import UnidadeMedida

class ProdutoSerializer(serializers.ModelSerializer):
    """Retorna os dados do produto já com os detalhes de categoria e unidade padrão."""

    categoria = CategoriaSerializer(read_only=True)
    categoria_id = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(),
        source="categoria",
        write_only=True,
    )
    unidade_padrao = UnidadeMedidaSerializer(read_only=True)
    unidade_padrao_id = serializers.PrimaryKeyRelatedField(
        queryset=UnidadeMedida.objects.all(),
        source="unidade_padrao",
        write_only=True,
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Produto
        fields = [
            "id",
            "nome",
            "categoria",
            "categoria_id",
            "unidade_padrao",
            "unidade_padrao_id",
            "ativo",
        ]
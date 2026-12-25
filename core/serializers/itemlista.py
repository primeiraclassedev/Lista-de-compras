from rest_framework import serializers

from .unidademedida import UnidadeMedidaSerializer
from .produto import ProdutoSerializer

from ..models.itemlista import ItemLista
from ..models.produto import Produto
from ..models.unidademedida import UnidadeMedida


class ItemListaSerializer(serializers.ModelSerializer):
    """Serializer de item dentro de uma lista de compras."""

    produto = ProdutoSerializer(read_only=True)
    produto_id = serializers.PrimaryKeyRelatedField(
        queryset=Produto.objects.filter(ativo=True),
        source="produto",
        write_only=True,
    )
    unidade = UnidadeMedidaSerializer(read_only=True)
    unidade_id = serializers.PrimaryKeyRelatedField(
        queryset=UnidadeMedida.objects.all(),
        source="unidade",
        write_only=True,
    )

    class Meta:
        model = ItemLista
        fields = [
            "id",
            "lista",
            "produto",
            "produto_id",
            "quantidade",
            "unidade",
            "unidade_id",
            "especificacao",
            "comprado",
            "ordem",
        ]
        read_only_fields = ["id"]
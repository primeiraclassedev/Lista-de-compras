from rest_framework import serializers

from ..models.listacompras import ListaCompras

from .itemlista import ItemListaSerializer


class ListaComprasResumoSerializer(serializers.ModelSerializer):
    """Usado no Dashboard para listar as listas sem pesar o payload."""

    total_itens = serializers.SerializerMethodField()
    itens_comprados = serializers.SerializerMethodField()

    class Meta:
        model = ListaCompras
        fields = [
            "id",
            "titulo",
            "data_criacao",
            "atualizada_em",
            "concluida",
            "token_compartilhamento",
            "total_itens",
            "itens_comprados",
        ]
        read_only_fields = ["id", "data_criacao", "atualizada_em", "token_compartilhamento"]

    def get_total_itens(self, obj):
        return obj.itens.count()

    def get_itens_comprados(self, obj):
        return obj.itens.filter(comprado=True).count()


class ListaComprasDetalheSerializer(serializers.ModelSerializer):
    """Usado na tela de detalhes/checklist e na visualização compartilhada."""

    itens = ItemListaSerializer(many=True, read_only=True)
    total_itens = serializers.SerializerMethodField()
    itens_comprados = serializers.SerializerMethodField()

    class Meta:
        model = ListaCompras
        fields = [
            "id",
            "titulo",
            "data_criacao",
            "atualizada_em",
            "concluida",
            "token_compartilhamento",
            "total_itens",
            "itens_comprados",
            "itens",
        ]
        read_only_fields = ["id", "data_criacao", "atualizada_em", "token_compartilhamento"]

    def get_total_itens(self, obj):
        return obj.itens.count()

    def get_itens_comprados(self, obj):
        return obj.itens.filter(comprado=True).count()
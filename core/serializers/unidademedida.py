from rest_framework import serializers
from ..models.unidademedida import UnidadeMedida

class UnidadeMedidaSerializer(serializers.ModelSerializer):
    class Meta:
        model = UnidadeMedida
        fields = [
            "id",
            "nome",
            "sigla",
        ]
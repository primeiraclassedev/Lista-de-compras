from rest_framework import serializers
from ..models.categoria import Categoria


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = [
            "id",
            "nome",
            "slug",
            "icone",
            "cor",
            "ordem",
        ]
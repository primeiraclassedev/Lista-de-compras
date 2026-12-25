from django.db import models
from .categoria import Categoria
from .unidademedida import UnidadeMedida

class Produto(models.Model):
    nome = models.CharField(max_length=150)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="produtos",
    )
    unidade_padrao = models.ForeignKey(
        UnidadeMedida,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="produtos_padrao",
    )
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"
        ordering = ["nome"]
        constraints = [
            models.UniqueConstraint(
                fields=["nome", "categoria"],
                name="unique_produto_por_categoria",
            )
        ]

    def __str__(self):
        return f"{self.nome} ({self.categoria.nome})"
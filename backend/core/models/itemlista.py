from django.db import models

from .produto import Produto
from .listacompras import ListaCompras
from .unidademedida import UnidadeMedida


class ItemLista(models.Model):
    lista = models.ForeignKey(
        ListaCompras,
        on_delete=models.CASCADE,
        related_name="itens",
    )
    produto = models.ForeignKey(
        Produto,
        on_delete=models.PROTECT,
        related_name="itens_em_listas",
    )
    quantidade = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=1,
    )
    unidade = models.ForeignKey(
        UnidadeMedida,
        on_delete=models.PROTECT,
        related_name="itens_lista",
    )
    especificacao = models.CharField(
        max_length=120,
        blank=True,
        help_text="Tipo, sabor, marca ou observação (ex: Desnatado, Morango)",
    )
    comprado = models.BooleanField(default=False)
    ordem = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Item da Lista"
        verbose_name_plural = "Itens da Lista"
        ordering = ["produto__categoria__ordem", "ordem", "produto__nome"]

    def __str__(self):
        extra = f" - {self.especificacao}" if self.especificacao else ""
        return f"{self.quantidade} {self.unidade.sigla} de {self.produto.nome}{extra}"
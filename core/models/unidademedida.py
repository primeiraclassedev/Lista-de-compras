from django.db import models

class UnidadeMedida(models.Model):
    nome = models.CharField(max_length=50, unique=True)  # Ex: Quilo, Caixa, Litro
    sigla = models.CharField(max_length=10, unique=True)  # Ex: kg, cx, L

    class Meta:
        verbose_name = "Unidade de Medida"
        verbose_name_plural = "Unidades de Medida"
        ordering = ["nome"]

    def __str__(self):
        return f"{self.nome} ({self.sigla})"
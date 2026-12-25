from django.db import models


class Categoria(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    icone = models.CharField(max_length=50, blank=True, help_text="Nome do ícone ou emoji")
    cor = models.CharField(max_length=20, blank=True, help_text="Ex: #22c55e")
    ordem = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
        ordering = ["ordem", "nome"]

    def __str__(self):
        return self.nome


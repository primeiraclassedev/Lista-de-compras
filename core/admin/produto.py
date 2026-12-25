from django.contrib import admin
from ..models.produto import Produto


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ("nome", "categoria", "unidade_padrao", "ativo")
    list_filter = ("categoria", "ativo", "unidade_padrao")
    list_editable = ("ativo",)
    search_fields = ("nome", "categoria__nome")
    autocomplete_fields = ("categoria", "unidade_padrao")
    ordering = ("categoria__ordem", "nome")
from django.contrib import admin
from ..models.categoria import Categoria

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nome", "slug", "icone", "cor", "ordem")
    list_editable = ("ordem",)
    search_fields = ("nome", "slug")
    prepopulated_fields = {"slug": ("nome",)}
    ordering = ("ordem", "nome")
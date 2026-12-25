from django.contrib import admin
from ..models.itemlista import ItemLista

@admin.register(ItemLista)
class ItemListaAdmin(admin.ModelAdmin):
    list_display = ("produto", "lista", "quantidade", "unidade", "especificacao", "comprado")
    list_filter = ("comprado", "unidade", "produto__categoria")
    list_editable = ("comprado",)
    search_fields = ("produto__nome", "lista__titulo", "especificacao")
    autocomplete_fields = ("lista", "produto", "unidade")
    ordering = ("lista", "produto__categoria__ordem", "ordem")
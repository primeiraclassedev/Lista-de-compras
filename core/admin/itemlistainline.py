from django.contrib import admin
from ..models.itemlista import ItemLista

class ItemListaInline(admin.TabularInline):
    model = ItemLista
    extra = 1
    fields = ("produto", "quantidade", "unidade", "especificacao", "comprado", "ordem")
    autocomplete_fields = ("produto", "unidade")
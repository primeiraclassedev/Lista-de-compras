from django.contrib import admin
from ..models.listacompras import ListaCompras
from ..models.itemlista import ItemLista

class ItemListaInline(admin.TabularInline):
    model = ItemLista
    extra = 1
    fields = ("produto", "quantidade", "unidade", "especificacao", "comprado", "ordem")
    autocomplete_fields = ("produto", "unidade")

@admin.register(ListaCompras)
class ListaComprasAdmin(admin.ModelAdmin):
    list_display = ("titulo", "usuario", "concluida", "total_itens", "data_criacao")
    list_filter = ("concluida", "data_criacao")
    search_fields = ("titulo", "usuario__nome", "usuario__email")
    readonly_fields = ("id", "token_compartilhamento", "data_criacao", "atualizada_em")
    autocomplete_fields = ("usuario",)
    inlines = [ItemListaInline]
    ordering = ("-data_criacao",)

    @admin.display(description="Qtd. Itens")
    def total_itens(self, obj):
        return obj.itens.count()
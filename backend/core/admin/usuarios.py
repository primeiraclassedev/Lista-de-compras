from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html

from ..models.usuarios import Usuario

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = (
        "username",
        "nome",
        "email",
        "idade_exibicao",
        "ativo",
        "miniatura_foto",
    )
    list_filter = ("ativo", )
    search_fields = ("username", "nome", "email")
    readonly_fields = (
        "criado_em",
        "last_login",
        "date_joined",
        "idade_exibicao",
        "telefone_formatado",
        "preview_foto",
    )
    ordering = ("nome", "email")

    fieldsets = (
        ("Credenciais", {"fields": ("username", "password")}),
        (
            "Dados Pessoais",
            {
                "fields": (
                    "nome",
                    "email",
                    "cpf",                    
                    "data_nascimento",
                    "idade_exibicao",
                    "telefone",
                    "telefone_formatado",
                    "foto",
                    "preview_foto",
                )
            },
        ),
        (
            "Datas de Acesso",
            {"fields": ("criado_em", "last_login", "date_joined"), "classes": ("collapse",)},
        ),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "username", "password"),
            },
        ),
    )


    @admin.display(description="Idade")
    def idade_exibicao(self, obj):
        return f"{obj.idade} anos" if obj.idade is not None else "-"

    @admin.display(description="Foto")
    def miniatura_foto(self, obj):
        if obj.foto:
            return format_html(
                '<img src="{}" style="width: 36px; height: 36px; object-fit: cover; border-radius: 50%;" />',
                obj.foto.url,
            )
        return "-"

    @admin.display(description="Visualização da Foto")
    def preview_foto(self, obj):
        if obj.foto:
            return format_html(
                '<img src="{}" style="max-height: 180px; border-radius: 8px;" />', obj.foto.url
            )
        return "Sem foto anexada"

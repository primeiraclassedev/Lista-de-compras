from django.db import models


from django.conf import settings

import uuid

class ListaCompras(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="listas_compras",
    )
    titulo = models.CharField(max_length=150)
    data_criacao = models.DateTimeField(auto_now_add=True)
    atualizada_em = models.DateTimeField(auto_now=True)
    concluida = models.BooleanField(default=False)
    token_compartilhamento = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    class Meta:
        verbose_name = "Lista de Compras"
        verbose_name_plural = "Listas de Compras"
        ordering = ["-data_criacao"]

    def __str__(self):
        return f"{self.titulo} - {self.usuario}"

    def duplicar(self, novo_titulo=None):
        from .itemlista import ItemLista

        nova_lista = ListaCompras.objects.create(
            usuario=self.usuario,
            titulo=novo_titulo or f"{self.titulo} (Cópia)",
            concluida=False,
        )
        itens_copiados = [
            ItemLista(
                lista=nova_lista,
                produto=item.produto,
                quantidade=item.quantidade,
                unidade=item.unidade,
                especificacao=item.especificacao,
                comprado=False,
                ordem=item.ordem,
            )
            for item in self.itens.all()
        ]
        ItemLista.objects.bulk_create(itens_copiados)
        return nova_lista
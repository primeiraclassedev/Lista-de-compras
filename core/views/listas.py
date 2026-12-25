"""Views das listas de compras do usuário autenticado.

Fluxo: consultar as minhas listas, criar (título + itens de uma vez),
editar salvando o conjunto de itens, apagar, duplicar e a função
"comprar" (marcar item como comprado ou não, um a um ou em lote).
Toda lista é acessada somente pelo dono: lista de outro usuário
responde 404, como se não existisse.
"""

from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from ..models.itemlista import ItemLista
from ..models.listacompras import ListaCompras
from ..models.produto import Produto
from ..models.unidademedida import UnidadeMedida
from ..serializers.itemlista import ItemListaSerializer
from ..serializers.listacompras import (
    ListaComprasDetalheSerializer,
    ListaComprasResumoSerializer,
)


class _ItemEntradaSerializer(serializers.Serializer):
    """Item como o front envia ao criar/editar a lista."""

    produto_id = serializers.PrimaryKeyRelatedField(
        queryset=Produto.objects.filter(ativo=True), source="produto"
    )
    quantidade = serializers.DecimalField(
        max_digits=8, decimal_places=2, default=Decimal("1")
    )
    unidade_id = serializers.PrimaryKeyRelatedField(
        queryset=UnidadeMedida.objects.all(), source="unidade"
    )
    especificacao = serializers.CharField(
        max_length=120, required=False, allow_blank=True, default=""
    )
    comprado = serializers.BooleanField(required=False, default=False)
    ordem = serializers.IntegerField(required=False, min_value=0, default=0)

    def validate_quantidade(self, valor):
        if valor <= 0:
            raise serializers.ValidationError("A quantidade deve ser maior que zero.")
        return valor


class _ListaEntradaSerializer(serializers.Serializer):
    """Corpo de criação/edição da lista.

    Na edição (PUT/PATCH), se `itens` vier no corpo, ele substitui o
    conjunto inteiro de itens da lista — é o "salvar as modificações".
    Se `itens` não vier, os itens atuais são mantidos.
    """

    titulo = serializers.CharField(max_length=150, required=False)
    concluida = serializers.BooleanField(required=False)
    itens = _ItemEntradaSerializer(many=True, required=False)


def _minhas_listas(request):
    return (
        ListaCompras.objects.filter(usuario=request.user)
        .prefetch_related("itens__produto__categoria", "itens__unidade")
        .order_by("-atualizada_em", "-data_criacao")
    )


def _minha_lista(request, pk):
    return get_object_or_404(_minhas_listas(request), pk=pk)


def _substituir_itens(lista, itens_validados):
    """Apaga os itens atuais e grava o novo conjunto (dentro da transação)."""
    lista.itens.all().delete()
    ItemLista.objects.bulk_create(
        [ItemLista(lista=lista, **item) for item in itens_validados]
    )


def _detalhe(lista, status_code=status.HTTP_200_OK):
    # Recarrega para trazer os itens recém-gravados e os contadores certos.
    lista = (
        ListaCompras.objects.prefetch_related(
            "itens__produto__categoria", "itens__unidade"
        ).get(pk=lista.pk)
    )
    return Response(ListaComprasDetalheSerializer(lista).data, status=status_code)


class ListaListCreateView(APIView):
    """GET /api/listas/ — minhas listas (resumo, paginado).
    POST /api/listas/ — cria a lista com os itens de uma vez.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        paginador = PageNumberPagination()
        pagina = paginador.paginate_queryset(_minhas_listas(request), request)
        serializer = ListaComprasResumoSerializer(pagina, many=True)
        return paginador.get_paginated_response(serializer.data)

    def post(self, request):
        serializer = _ListaEntradaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dados = serializer.validated_data
        if not dados.get("titulo"):
            return Response(
                {"titulo": "Informe o título da lista."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        with transaction.atomic():
            lista = ListaCompras.objects.create(
                usuario=request.user,
                titulo=dados["titulo"],
                concluida=dados.get("concluida", False),
            )
            _substituir_itens(lista, dados.get("itens", []))
        return _detalhe(lista, status.HTTP_201_CREATED)


class ListaDetailView(APIView):
    """GET/PUT/PATCH/DELETE /api/listas/{id}/ — só a lista do próprio dono."""

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        return _detalhe(_minha_lista(request, pk))

    def _editar(self, request, pk, parcial):
        lista = _minha_lista(request, pk)
        serializer = _ListaEntradaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dados = serializer.validated_data
        if not parcial and not dados.get("titulo"):
            return Response(
                {"titulo": "Informe o título da lista."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        with transaction.atomic():
            if "titulo" in dados:
                lista.titulo = dados["titulo"]
            if "concluida" in dados:
                lista.concluida = dados["concluida"]
            lista.save()  # atualiza atualizada_em
            if "itens" in dados:
                _substituir_itens(lista, dados["itens"])
        return _detalhe(lista)

    def put(self, request, pk):
        return self._editar(request, pk, parcial=False)

    def patch(self, request, pk):
        return self._editar(request, pk, parcial=True)

    def delete(self, request, pk):
        _minha_lista(request, pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ListaDuplicarView(APIView):
    """POST /api/listas/{id}/duplicar/ — copia a lista com itens desmarcados.

    Aceita {"titulo": "..."} opcional; sem título, usa "<título> (Cópia)".
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        lista = _minha_lista(request, pk)
        titulo = (request.data.get("titulo") or "").strip() or None
        nova = lista.duplicar(novo_titulo=titulo)
        return _detalhe(nova, status.HTTP_201_CREATED)


class ComprarItemView(APIView):
    """POST /api/listas/{id}/itens/{item_id}/comprar/ — função "comprar".

    Com {"comprado": true|false} define o estado; sem corpo, inverte.
    Devolve o item atualizado.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, pk, item_id):
        lista = _minha_lista(request, pk)
        item = get_object_or_404(
            ItemLista.objects.select_related("produto__categoria", "unidade"),
            pk=item_id,
            lista=lista,
        )
        if "comprado" in request.data:
            if not isinstance(request.data["comprado"], bool):
                return Response(
                    {"comprado": "Informe true ou false."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            item.comprado = request.data["comprado"]
        else:
            item.comprado = not item.comprado
        item.save(update_fields=["comprado"])
        lista.save(update_fields=["atualizada_em"])
        return Response(ItemListaSerializer(item).data)


class _ComprarLoteSerializer(serializers.Serializer):
    itens = serializers.ListField(child=serializers.DictField(), allow_empty=False)


class ComprarLoteView(APIView):
    """POST /api/listas/{id}/comprar/ — salva a tela de compras de uma vez.

    Corpo: {"itens": [{"item_id": 1, "comprado": true}, ...]}
    (também aceita a lista pura, sem a chave "itens").
    Devolve a lista completa, com contadores atualizados.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        lista = _minha_lista(request, pk)
        corpo = request.data if isinstance(request.data, dict) else {"itens": request.data}
        serializer = _ComprarLoteSerializer(data=corpo)
        serializer.is_valid(raise_exception=True)

        itens_da_lista = {item.pk: item for item in lista.itens.all()}
        atualizacoes = []
        for entrada in serializer.validated_data["itens"]:
            item_id = entrada.get("item_id", entrada.get("id"))
            comprado = entrada.get("comprado")
            if item_id not in itens_da_lista or not isinstance(comprado, bool):
                return Response(
                    {
                        "itens": (
                            "Cada item precisa de item_id pertencente à lista "
                            "e comprado true/false."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            item = itens_da_lista[item_id]
            item.comprado = comprado
            atualizacoes.append(item)

        with transaction.atomic():
            ItemLista.objects.bulk_update(atualizacoes, ["comprado"])
            lista.save(update_fields=["atualizada_em"])
        return _detalhe(lista)


class ListaCompartilhadaView(APIView):
    """GET /api/listas/compartilhada/{token}/ — leitura pública pelo token.

    Quem tem o link de compartilhamento vê a lista e os itens, sem login.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, token):
        lista = get_object_or_404(
            ListaCompras.objects.prefetch_related(
                "itens__produto__categoria", "itens__unidade"
            ),
            token_compartilhamento=token,
        )
        return Response(ListaComprasDetalheSerializer(lista).data)

"""Views do perfil: ver, atualizar informações e trocar a senha."""

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from ..serializers.usuario import UsuarioAtualizarSerializer, UsuarioSerializer


class PerfilView(APIView):
    """GET /api/auth/me/ — meu perfil.
    PATCH /api/auth/me/ — atualiza nome, telefone, nascimento e foto.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UsuarioSerializer(request.user).data)

    def patch(self, request):
        serializer = UsuarioAtualizarSerializer(
            request.user, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UsuarioSerializer(request.user).data)


class _TrocarSenhaSerializer(serializers.Serializer):
    senha_atual = serializers.CharField(
        required=False, allow_blank=True, write_only=True
    )
    nova_senha = serializers.CharField(write_only=True)
    nova_senha_confirmacao = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs["nova_senha"] != attrs["nova_senha_confirmacao"]:
            raise serializers.ValidationError(
                {"nova_senha_confirmacao": "As senhas não conferem."}
            )
        return attrs


class TrocarSenhaView(APIView):
    """POST /api/auth/trocar-senha/ — troca (ou define) a senha da conta.

    Corpo: {"senha_atual": "...", "nova_senha": "...",
            "nova_senha_confirmacao": "..."}

    Conta criada pelo Google não tem senha utilizável: nesse caso a
    senha_atual é dispensada e a nova senha passa a valer também para
    o login por e-mail. Após a troca, os refresh tokens antigos são
    revogados (o access atual vale até expirar, no máximo 60 min).
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = _TrocarSenhaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dados = serializer.validated_data
        usuario = request.user

        if usuario.has_usable_password():
            if not dados.get("senha_atual"):
                return Response(
                    {"senha_atual": "Informe a senha atual."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if not usuario.check_password(dados["senha_atual"]):
                return Response(
                    {"senha_atual": "Senha atual incorreta."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        try:
            validate_password(dados["nova_senha"], user=usuario)
        except DjangoValidationError as erro:
            return Response(
                {"nova_senha": list(erro.messages)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        usuario.set_password(dados["nova_senha"])
        usuario.save(update_fields=["password"])
        self._revogar_refresh_tokens(usuario)
        return Response({"detail": "Senha alterada com sucesso."})

    @staticmethod
    def _revogar_refresh_tokens(usuario):
        try:
            from rest_framework_simplejwt.token_blacklist.models import (
                BlacklistedToken,
                OutstandingToken,
            )
        except ImportError:
            return
        for token in OutstandingToken.objects.filter(user=usuario):
            BlacklistedToken.objects.get_or_create(token=token)

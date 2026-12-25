"""Views de autenticação da API: cadastro, login, logout, Google e perfil."""

import urllib.request

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.files.base import ContentFile
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from ..models.usuarios import Usuario
from ..serializers.usuario import UsuarioRegistroSerializer, UsuarioSerializer


def _tokens_para(usuario):
    refresh = RefreshToken.for_user(usuario)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


def _resposta_com_tokens(usuario, status_code=status.HTTP_200_OK):
    return Response(
        {"usuario": UsuarioSerializer(usuario).data, **_tokens_para(usuario)},
        status=status_code,
    )


class CadastroView(APIView):
    """POST /api/auth/cadastro/ — cria a conta e já devolve os tokens."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = UsuarioRegistroSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # O serializer só exige 8 caracteres; sem isto, senha fraca
        # (ex.: "12345678") era aceita no cadastro. Aplica os mesmos
        # validadores do Django usados na troca de senha.
        dados = serializer.validated_data
        try:
            validate_password(
                dados["password"],
                user=Usuario(email=dados.get("email", ""), nome=dados.get("nome")),
            )
        except DjangoValidationError as erro:
            return Response(
                {"password": list(erro.messages)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        usuario = serializer.save()
        return _resposta_com_tokens(usuario, status.HTTP_201_CREATED)


class _LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})


class LoginView(APIView):
    """POST /api/auth/login/ — e-mail + senha, devolve access, refresh e usuário."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = _LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip()
        password = serializer.validated_data["password"]

        usuario = Usuario.objects.filter(email__iexact=email).first()
        if (
            usuario is None
            or not usuario.check_password(password)
            or not usuario.is_active
            or not usuario.ativo
        ):
            return Response(
                {"detail": "E-mail ou senha inválidos."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return _resposta_com_tokens(usuario)


class LogoutView(APIView):
    """POST /api/auth/logout/ — coloca o refresh token na blacklist."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh = request.data.get("refresh")
        if not refresh:
            return Response(
                {"refresh": "Informe o refresh token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            RefreshToken(refresh).blacklist()
        except TokenError:
            return Response(
                {"detail": "Refresh token inválido ou já revogado."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    """GET /api/auth/me/ — dados do usuário autenticado."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UsuarioSerializer(request.user).data)


def _validar_id_token_google(id_token):
    """Valida o ID token nos servidores do Google e devolve os claims.

    Levanta ValueError se o token for inválido, expirado ou de outro app.
    """
    from google.auth.transport import requests as google_requests
    from google.oauth2 import id_token as google_id_token

    return google_id_token.verify_oauth2_token(
        id_token,
        google_requests.Request(),
        settings.GOOGLE_CLIENT_ID,
    )


def _baixar_foto_google(usuario, picture_url):
    """Baixa a foto do perfil Google para o campo foto. Falha em silêncio."""
    if not picture_url or usuario.foto:
        return
    try:
        requisicao = urllib.request.Request(
            picture_url, headers={"User-Agent": "ListaDeCompras/1.0"}
        )
        with urllib.request.urlopen(requisicao, timeout=5) as resposta:
            conteudo = resposta.read()
        if conteudo:
            usuario.foto.save(f"google-{usuario.pk}.jpg", ContentFile(conteudo), save=True)
    except Exception:
        pass  # foto é opcional; nunca impede o login


class GoogleLoginView(APIView):
    """POST /api/auth/google/ — recebe {id_token} do front.

    Se já existir conta com o e-mail verificado do Google, entra nela.
    Se não existir, cria a conta (sem senha utilizável) e entra.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        if not getattr(settings, "GOOGLE_CLIENT_ID", ""):
            return Response(
                {"detail": "Login com Google não configurado no servidor."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        id_token = request.data.get("id_token")
        if not id_token:
            return Response(
                {"id_token": "Informe o ID token do Google."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            claims = _validar_id_token_google(id_token)
        except Exception:
            return Response(
                {"detail": "Token do Google inválido ou expirado."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        email = (claims.get("email") or "").strip()
        email_verificado = claims.get("email_verified") in (True, "true")
        if not email or not email_verificado:
            return Response(
                {"detail": "Conta Google sem e-mail verificado."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        usuario = Usuario.objects.filter(email__iexact=email).first()
        criado = False
        if usuario is None:
            usuario = Usuario(email=email, nome=(claims.get("name") or "")[:100])
            usuario.set_unusable_password()
            usuario.save()  # username é gerado no save() do model
            criado = True
        elif not usuario.nome and claims.get("name"):
            usuario.nome = claims["name"][:100]
            usuario.save(update_fields=["nome"])

        if not usuario.is_active or not usuario.ativo:
            return Response(
                {"detail": "Conta desativada."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        _baixar_foto_google(usuario, claims.get("picture"))
        return _resposta_com_tokens(
            usuario, status.HTTP_201_CREATED if criado else status.HTTP_200_OK
        )

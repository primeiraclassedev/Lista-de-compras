"""Testes de autenticação: cadastro, login, logout, refresh e Google."""

from unittest.mock import patch

from django.test import override_settings
from rest_framework import status

from core.models.usuarios import Usuario

from .helpers import SENHA_FORTE, BaseAPITestCase, criar_usuario

CADASTRO = "/api/auth/cadastro/"
LOGIN = "/api/auth/login/"
LOGOUT = "/api/auth/logout/"
REFRESH = "/api/auth/token/refresh/"
GOOGLE = "/api/auth/google/"
ME = "/api/auth/me/"


def dados_cadastro(**sobrescrever):
    dados = {
        "nome": "Maria Silva",
        "email": "maria@exemplo.com",
        "telefone": "(86) 99999-1234",
        "password": SENHA_FORTE,
        "password_confirm": SENHA_FORTE,
    }
    dados.update(sobrescrever)
    return dados


class CadastroTests(BaseAPITestCase):
    def test_cadastro_cria_conta_e_devolve_tokens(self):
        resposta = self.client.post(CADASTRO, dados_cadastro(), format="json")

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", resposta.data)
        self.assertIn("refresh", resposta.data)
        self.assertEqual(resposta.data["usuario"]["email"], "maria@exemplo.com")
        self.assertEqual(resposta.data["usuario"]["primeiro_nome"], "Maria")
        # Telefone salvo só com dígitos, exibido formatado.
        self.assertEqual(resposta.data["usuario"]["telefone"], "86999991234")
        self.assertEqual(
            resposta.data["usuario"]["telefone_formatado"], "(86) 99999-1234"
        )
        usuario = Usuario.objects.get(email="maria@exemplo.com")
        self.assertTrue(usuario.username)
        self.assertTrue(usuario.check_password(SENHA_FORTE))

    def test_cadastro_senhas_diferentes_retorna_400(self):
        resposta = self.client.post(
            CADASTRO,
            dados_cadastro(password_confirm="OutraSenha!2026"),
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password_confirm", resposta.data)
        self.assertFalse(Usuario.objects.filter(email="maria@exemplo.com").exists())

    def test_cadastro_email_duplicado_retorna_400(self):
        criar_usuario(email="maria@exemplo.com")
        resposta = self.client.post(CADASTRO, dados_cadastro(), format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", resposta.data)
        self.assertEqual(Usuario.objects.filter(email="maria@exemplo.com").count(), 1)

    def test_cadastro_senha_curta_retorna_400(self):
        resposta = self.client.post(
            CADASTRO,
            dados_cadastro(password="Ab1!xyz", password_confirm="Ab1!xyz"),
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Usuario.objects.filter(email="maria@exemplo.com").exists())

    def test_cadastro_senha_fraca_retorna_400(self):
        # 8 caracteres, mas só números e comum: os validadores do Django
        # precisam barrar, não só o min_length do serializer.
        resposta = self.client.post(
            CADASTRO,
            dados_cadastro(password="12345678", password_confirm="12345678"),
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Usuario.objects.filter(email="maria@exemplo.com").exists())


class LoginTests(BaseAPITestCase):
    def setUp(self):
        self.usuario = criar_usuario(email="joao@exemplo.com")

    def test_login_ok_devolve_tokens_e_usuario(self):
        resposta = self.client.post(
            LOGIN,
            {"email": "joao@exemplo.com", "password": SENHA_FORTE},
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertIn("access", resposta.data)
        self.assertIn("refresh", resposta.data)
        self.assertEqual(resposta.data["usuario"]["id"], self.usuario.id)

    def test_login_email_maiusculas_funciona(self):
        resposta = self.client.post(
            LOGIN,
            {"email": "JOAO@exemplo.com", "password": SENHA_FORTE},
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

    def test_login_senha_errada_retorna_401_generico(self):
        resposta = self.client.post(
            LOGIN,
            {"email": "joao@exemplo.com", "password": "SenhaErrada!2026"},
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(resposta.data["detail"], "E-mail ou senha inválidos.")

    def test_login_email_inexistente_retorna_401_generico(self):
        resposta = self.client.post(
            LOGIN,
            {"email": "ninguem@exemplo.com", "password": SENHA_FORTE},
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)
        # Mesma mensagem da senha errada: não revela se a conta existe.
        self.assertEqual(resposta.data["detail"], "E-mail ou senha inválidos.")


class MeLogoutRefreshTests(BaseAPITestCase):
    def setUp(self):
        self.usuario = criar_usuario(email="ana@exemplo.com", nome="Ana Souza")

    def _login(self):
        resposta = self.client.post(
            LOGIN, {"email": "ana@exemplo.com", "password": SENHA_FORTE}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        return resposta.data

    def test_me_com_token_retorna_perfil(self):
        tokens = self._login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        resposta = self.client.get(ME)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["email"], "ana@exemplo.com")
        self.assertEqual(resposta.data["primeiro_nome"], "Ana")

    def test_me_sem_token_retorna_401(self):
        resposta = self.client.get(ME)
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_com_token_invalido_retorna_401(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer token-lixo")
        resposta = self.client.get(ME)
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_gera_novo_access_e_rotaciona(self):
        tokens = self._login()
        resposta = self.client.post(
            REFRESH, {"refresh": tokens["refresh"]}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertIn("access", resposta.data)
        self.assertIn("refresh", resposta.data)
        self.assertNotEqual(resposta.data["refresh"], tokens["refresh"])

        # O refresh antigo foi invalidado pela rotação (blacklist).
        reuso = self.client.post(REFRESH, {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(reuso.status_code, status.HTTP_401_UNAUTHORIZED)

        # O novo refresh continua válido.
        novo = self.client.post(
            REFRESH, {"refresh": resposta.data["refresh"]}, format="json"
        )
        self.assertEqual(novo.status_code, status.HTTP_200_OK)

    def test_logout_invalida_refresh(self):
        tokens = self._login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        resposta = self.client.post(
            LOGOUT, {"refresh": tokens["refresh"]}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)

        self.client.credentials()
        reuso = self.client.post(REFRESH, {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(reuso.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_logout_sem_refresh_retorna_400(self):
        tokens = self._login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        resposta = self.client.post(LOGOUT, {}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_logout_sem_autenticacao_retorna_401(self):
        resposta = self.client.post(LOGOUT, {"refresh": "x"}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)


@override_settings(GOOGLE_CLIENT_ID="client-id-de-teste")
class GoogleLoginTests(BaseAPITestCase):
    """A validação do token é mockada no ponto onde a view a chama."""

    def _post_google(self, claims=None, erro=None):
        alvo = "core.views.auth._validar_id_token_google"
        # Sem baixar foto de verdade nos testes.
        with patch("core.views.auth._baixar_foto_google"), patch(alvo) as validar:
            if erro is not None:
                validar.side_effect = erro
            else:
                validar.return_value = claims
            return self.client.post(GOOGLE, {"id_token": "token-fake"}, format="json")

    def test_google_token_invalido_retorna_401(self):
        resposta = self._post_google(erro=ValueError("token inválido"))
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Usuario.objects.count(), 0)

    def test_google_sem_id_token_retorna_400(self):
        resposta = self.client.post(GOOGLE, {}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_google_cria_conta_nova(self):
        resposta = self._post_google(
            claims={
                "email": "novo@gmail.com",
                "email_verified": True,
                "name": "Novo Usuário",
                "picture": "https://exemplo.com/foto.jpg",
            }
        )
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", resposta.data)
        self.assertIn("refresh", resposta.data)
        usuario = Usuario.objects.get(email="novo@gmail.com")
        self.assertEqual(usuario.nome, "Novo Usuário")
        self.assertTrue(usuario.username)
        # Conta Google nasce sem senha utilizável.
        self.assertFalse(usuario.has_usable_password())

    def test_google_entra_em_conta_existente(self):
        existente = criar_usuario(email="ja@exemplo.com", nome="Já Existe")
        resposta = self._post_google(
            claims={"email": "ja@exemplo.com", "email_verified": True, "name": "Outro"}
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["usuario"]["id"], existente.id)
        self.assertEqual(Usuario.objects.filter(email="ja@exemplo.com").count(), 1)

    def test_google_email_nao_verificado_e_recusado(self):
        resposta = self._post_google(
            claims={"email": "sem@exemplo.com", "email_verified": False, "name": "Sem"}
        )
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(Usuario.objects.filter(email="sem@exemplo.com").exists())


@override_settings(GOOGLE_CLIENT_ID="")
class GoogleNaoConfiguradoTests(BaseAPITestCase):
    def test_google_sem_client_id_retorna_503(self):
        resposta = self.client.post(GOOGLE, {"id_token": "token-fake"}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)

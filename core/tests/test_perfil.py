"""Testes do perfil: ver, atualizar e trocar a senha."""

from rest_framework import status

from .helpers import (
    NOVA_SENHA_FORTE,
    SENHA_FORTE,
    BaseAPITestCase,
    criar_usuario,
)

ME = "/api/auth/me/"
TROCAR_SENHA = "/api/auth/trocar-senha/"
LOGIN = "/api/auth/login/"
REFRESH = "/api/auth/token/refresh/"


class PerfilTests(BaseAPITestCase):
    def setUp(self):
        self.usuario = criar_usuario(
            email="perfil@exemplo.com", nome="Perfil Teste", telefone="86999990000"
        )
        self.refresh = self.autenticar(self.usuario)

    def test_ver_perfil(self):
        resposta = self.client.get(ME)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["email"], "perfil@exemplo.com")
        self.assertEqual(resposta.data["nome"], "Perfil Teste")
        self.assertEqual(resposta.data["telefone_formatado"], "(86) 99999-0000")

    def test_atualizar_perfil(self):
        resposta = self.client.patch(
            ME,
            {
                "nome": "Nome Novo",
                "telefone": "(86) 98888-7777",
                "data_nascimento": "1990-05-20",
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["nome"], "Nome Novo")
        # Telefone volta a ser salvo só com dígitos.
        self.assertEqual(resposta.data["telefone"], "86988887777")
        self.assertEqual(resposta.data["data_nascimento"], "1990-05-20")
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.nome, "Nome Novo")

    def test_atualizar_perfil_nao_altera_email(self):
        resposta = self.client.patch(
            ME, {"email": "outro@exemplo.com"}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["email"], "perfil@exemplo.com")

    def test_perfil_sem_login_retorna_401(self):
        self.client.credentials()
        self.assertEqual(self.client.get(ME).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            self.client.patch(ME, {"nome": "X"}, format="json").status_code,
            status.HTTP_401_UNAUTHORIZED,
        )


class TrocarSenhaTests(BaseAPITestCase):
    def setUp(self):
        self.usuario = criar_usuario(email="senha@exemplo.com")
        self.refresh = self.autenticar(self.usuario)

    def _trocar(self, **sobrescrever):
        corpo = {
            "senha_atual": SENHA_FORTE,
            "nova_senha": NOVA_SENHA_FORTE,
            "nova_senha_confirmacao": NOVA_SENHA_FORTE,
        }
        corpo.update(sobrescrever)
        return self.client.post(TROCAR_SENHA, corpo, format="json")

    def test_trocar_senha_com_sucesso(self):
        resposta = self._trocar()
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

        self.client.credentials()
        login_nova = self.client.post(
            LOGIN,
            {"email": "senha@exemplo.com", "password": NOVA_SENHA_FORTE},
            format="json",
        )
        self.assertEqual(login_nova.status_code, status.HTTP_200_OK)
        login_antiga = self.client.post(
            LOGIN,
            {"email": "senha@exemplo.com", "password": SENHA_FORTE},
            format="json",
        )
        self.assertEqual(login_antiga.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_trocar_senha_revoga_refresh_antigo(self):
        self.assertEqual(self._trocar().status_code, status.HTTP_200_OK)
        self.client.credentials()
        resposta = self.client.post(
            REFRESH, {"refresh": str(self.refresh)}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_senha_atual_errada_retorna_400(self):
        resposta = self._trocar(senha_atual="SenhaErrada!2026")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("senha_atual", resposta.data)
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password(SENHA_FORTE))

    def test_sem_senha_atual_retorna_400(self):
        resposta = self.client.post(
            TROCAR_SENHA,
            {
                "nova_senha": NOVA_SENHA_FORTE,
                "nova_senha_confirmacao": NOVA_SENHA_FORTE,
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("senha_atual", resposta.data)

    def test_nova_senha_fraca_retorna_400(self):
        resposta = self._trocar(nova_senha="12345678", nova_senha_confirmacao="12345678")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("nova_senha", resposta.data)

    def test_confirmacao_divergente_retorna_400(self):
        resposta = self._trocar(nova_senha_confirmacao="Diferente!2027")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("nova_senha_confirmacao", resposta.data)

    def test_conta_google_define_senha_sem_senha_atual(self):
        google = criar_usuario(email="google@exemplo.com", senha=None)
        self.assertFalse(google.has_usable_password())
        self.autenticar(google)

        resposta = self.client.post(
            TROCAR_SENHA,
            {
                "nova_senha": NOVA_SENHA_FORTE,
                "nova_senha_confirmacao": NOVA_SENHA_FORTE,
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

        # Agora também entra por e-mail + senha.
        self.client.credentials()
        login = self.client.post(
            LOGIN,
            {"email": "google@exemplo.com", "password": NOVA_SENHA_FORTE},
            format="json",
        )
        self.assertEqual(login.status_code, status.HTTP_200_OK)

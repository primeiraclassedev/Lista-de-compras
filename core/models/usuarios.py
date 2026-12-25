from django.db import models
from django.contrib.auth.models import AbstractUser

from ..utils.campos import apenas_digitos
from ..utils.telefone import formatar_telefone

from datetime import date

import random
import string

class Usuario(AbstractUser):
    username = models.CharField("Username", max_length=100, unique=True)
    nome = models.CharField("Nome completo", max_length=100, blank=True, null=True)
    email = models.EmailField("Email", unique=True)
    telefone = models.CharField("Telefone", max_length=15, blank=True, null=True)
    data_nascimento = models.DateField("Data de Nascimento", null=True, blank=True)
    foto = models.ImageField("Foto de Usuario", upload_to="usuarios/fotos/", blank=True, null=True)
    codigo = models.CharField("Matrícula", max_length=20, blank=True, null=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    ativo = models.BooleanField("Ativo", default=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def _sanitizar_campos(self):
        self.telefone = apenas_digitos(self.telefone)

    def gerar_username(self):
        base_username = self.email.split("@")[0] if self.email and "@" in self.email else (self.email or "usuario")
        while True:
            numeros = "".join(random.choices(string.digits, k=4))
            candidato = f"{base_username}{numeros}"
            if not Usuario.objects.filter(username=candidato).exists():
                return candidato

    @property
    def primeiro_nome(self):
        return self.nome.split()[0] if self.nome else ""

    @property
    def telefone_formatado(self):
        return formatar_telefone(self.telefone)


    @property
    def idade(self) -> int | None:
        """Calcula a idade exata com base na data de nascimento e no dia atual."""
        if not self.data_nascimento:
            return None
        hoje = date.today()
        fez_aniversario_este_ano = (hoje.month, hoje.day) >= (self.data_nascimento.month, self.data_nascimento.day)
        return hoje.year - self.data_nascimento.year - (0 if fez_aniversario_este_ano else 1)    

    def clean(self):
        super().clean()
        self._sanitizar_campos()

    def save(self, *args, **kwargs):
        self._sanitizar_campos()
        if not self.username:
            self.username = self.gerar_username()  # Corrigido: chamada do método com ()

        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome or self.email

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
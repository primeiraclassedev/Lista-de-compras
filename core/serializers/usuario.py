from rest_framework import serializers
from ..models.usuarios import Usuario


class UsuarioSerializer(serializers.ModelSerializer):
    """Para leitura/exibição dos dados do usuário (inclui as properties do model)."""

    primeiro_nome = serializers.ReadOnlyField()
    telefone_formatado = serializers.ReadOnlyField()
    idade = serializers.ReadOnlyField()

    class Meta:
        model = Usuario
        fields = [
            "id",
            "username",
            "nome",
            "primeiro_nome",
            "email",
            "telefone",
            "telefone_formatado",
            "data_nascimento",
            "idade",
            "foto",
            "codigo",
            "criado_em",
            "ativo",
        ]
        read_only_fields = ["id", "username", "criado_em", "ativo"]


class UsuarioRegistroSerializer(serializers.ModelSerializer):
    """Para criação de conta (gera o username automaticamente via save() do model)."""

    password = serializers.CharField(
        write_only=True,
        required=True,
        min_length=8,
        style={"input_type": "password"},
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )

    class Meta:
        model = Usuario
        fields = [
            "id",
            "nome",
            "email",
            "telefone",
            "data_nascimento",
            "foto",
            "codigo",
            "password",
            "password_confirm",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "As senhas não conferem."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")

        # Cria a instância sem passar username para acionar self.gerar_username() no save()
        usuario = Usuario(**validated_data)
        usuario.set_password(password)
        usuario.save()
        return usuario


class UsuarioAtualizarSerializer(serializers.ModelSerializer):
    """Para edição do perfil do usuário autenticado (sem alterar senha ou email)."""

    class Meta:
        model = Usuario
        fields = [
            "nome",
            "telefone",
            "data_nascimento",
            "foto",
        ]
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class UsuarioSerializer(serializers.ModelSerializer):
    rol = serializers.CharField(source='perfil.rol', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'rol']


class RegistroSerializer(serializers.ModelSerializer):
    # No hay campo "rol" a propósito: si se aceptara, cualquiera podría
    # registrarse como admin.
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('Ya existe un usuario con este correo.')
        return value

    def validate(self, attrs):
        candidato = User(username=attrs['username'], email=attrs['email'])
        try:
            validate_password(attrs['password'], candidato)
        except DjangoValidationError as error:
            raise serializers.ValidationError({'password': error.messages})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        # create_user guarda la contraseña hasheada, nunca en texto plano.
        return User.objects.create_user(**validated_data)

    def to_representation(self, instance):
        return UsuarioSerializer(instance).data


class LoginSerializer(TokenObtainPairSerializer):
    """Además de los tokens, devuelve el usuario para que React conozca su rol."""

    default_error_messages = {
        'no_active_account': 'Usuario o contraseña incorrectos.',
    }

    def validate(self, attrs):
        data = super().validate(attrs)
        data['usuario'] = UsuarioSerializer(self.user).data
        return data

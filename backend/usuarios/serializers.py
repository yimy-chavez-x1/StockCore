# revisa los datos de registro y login, y pasa los usuarios a json

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Perfil

User = get_user_model()


class UsuarioSerializer(serializers.ModelSerializer):
    rol = serializers.CharField(source='perfil.rol', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'rol']


class RegistroSerializer(serializers.ModelSerializer):
    # las cuentas nuevas parten como trabajador, el rol se cambia despues en usuarios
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
        # create_user guarda la clave con hash
        return User.objects.create_user(**validated_data)

    def to_representation(self, instance):
        return UsuarioSerializer(instance).data


class LoginSerializer(TokenObtainPairSerializer):
    """devuelve los tokens y tambien el usuario, react necesita el rol"""

    default_error_messages = {
        'no_active_account': 'Usuario o contraseña incorrectos.',
    }

    def validate(self, attrs):
        data = super().validate(attrs)
        data['usuario'] = UsuarioSerializer(self.user).data
        return data


class GestionUsuarioSerializer(serializers.ModelSerializer):
    """el admin solo puede cambiar el rol y si esta activo"""

    rol = serializers.ChoiceField(source='perfil.rol', choices=Perfil.Rol.choices)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'rol', 'is_active', 'date_joined']
        read_only_fields = ['username', 'email', 'date_joined']

    def validate(self, attrs):
        # para que un admin no se quite el acceso a si mismo
        if self.instance == self.context['request'].user:
            raise serializers.ValidationError('No puedes cambiar tu propio rol ni desactivarte.')
        return attrs

    @transaction.atomic
    def update(self, instance, validated_data):
        # el rol esta en Perfil, por eso se guarda aparte
        perfil = validated_data.pop('perfil', None)
        if perfil:
            instance.perfil.rol = perfil['rol']
            instance.perfil.save(update_fields=['rol'])
        return super().update(instance, validated_data)

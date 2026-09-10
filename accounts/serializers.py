from rest_framework import serializers
from django.contrib import auth
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import Usuario


class AccountDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = [
            'username', 'email', 'nome', 'sobrenome', 'telefone',
            'cpf', 'endereco', 'cidade', 'estado', 'cep',
        ]


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True)

    tokens = serializers.SerializerMethodField(read_only=True)

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        user = auth.authenticate(username=username, password=password)

        if not user:
            raise serializers.ValidationError('Credenciais invalidas, tente novamente')

        attrs['user'] = user
        return attrs

    def get_tokens(self, obj):
        user = obj['user']
        refresh = RefreshToken.for_user(user)
        refresh['details'] = AccountDetailsSerializer(user).data

        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    def create(self, validated_data):
        user = Usuario.objects.create_user(**validated_data)
        return user

    class Meta:
        model = Usuario
        fields = [
            'username', 'email', 'password', 'nome', 'sobrenome',
            'telefone', 'cpf', 'endereco', 'cidade', 'estado', 'cep',
        ]
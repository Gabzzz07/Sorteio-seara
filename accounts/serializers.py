from django.contrib import auth
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import User


class AccountDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'username', 'phone',
            'cpf', 'address', 'city', 'state', 'zip_code',
        ]


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(write_only=True)
    tokens = serializers.DictField(read_only=True)

    def validate(self, attrs):
        cpf = attrs.get('cpf')
        password = attrs.get('password')

        # Se o backend do Django utilizar o username padrão, busca o usuário pelo cpf
        if not user:
            try:
                user_obj = User.objects.get(cpf=cpf)
                user = auth.authenticate(username=user_obj.cpf, password=password)
            except User.DoesNotExist:
                pass

        if not user:
            raise serializers.ValidationError('Invalid credentials, please try again')

        # Gera os tokens JWT e inclui as informações da conta
        refresh = RefreshToken.for_user(user)
        refresh['details'] = AccountDetailsSerializer(user).data

        attrs['tokens'] = {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }

        return attrs


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

    class Meta:
        model = User
        fields = [
            'username', 'password', 'email',
            'phone', 'cpf', 'address', 'city', 'state', 'zip_code',
        ]
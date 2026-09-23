from django.contrib import auth

from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User


class AccountDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'username',
            'phone',
            'cpf',
            'address',
            'city',
            'state',
            'zip_code',
        ]


class LoginSerializer(serializers.Serializer):
    cpf = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True)
    tokens = serializers.DictField(read_only=True)

    def validate(self, attrs):
        cpf = attrs.get('cpf')
        password = attrs.get('password')

        try:
            user_obj = User.objects.get(cpf=cpf)
            user = auth.authenticate(
                username=user_obj.username,
                password=password
            )
        except User.DoesNotExist:
            user = None

        if not user:
            raise serializers.ValidationError(
                'Invalid credentials, please try again'
            )

        refresh = RefreshToken.for_user(user)
        refresh['details'] = AccountDetailsSerializer(user).data

        attrs['tokens'] = {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }

        return attrs


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    def create(self, validated_data):
        validated_data['username'] = validated_data['cpf']
        return User.objects.create_user(**validated_data)

    class Meta:
        model = User
        fields = [
            'username',
            'password',
            'email',
            'phone',
            'cpf',
            'address',
            'city',
            'state',
            'zip_code',
        ]
        read_only_fields = ['username']
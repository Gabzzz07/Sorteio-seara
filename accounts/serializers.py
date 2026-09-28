from django.contrib import auth

from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User
from addresses.models import Ceps, Cities, States


class AccountDetailsSerializer(serializers.ModelSerializer):
    city = serializers.PrimaryKeyRelatedField(read_only=True)
    state = serializers.PrimaryKeyRelatedField(read_only=True)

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

    city = serializers.PrimaryKeyRelatedField(
        queryset=Cities.objects.all(),
        required=False,
        allow_null=True
    )

    state = serializers.PrimaryKeyRelatedField(
        queryset=States.objects.all(),
        required=False,
        allow_null=True
    )

    zip_code = serializers.RegexField(
        regex=r'^\d{8}$',
        max_length=8,
        min_length=8
    )

    def validate(self, attrs):
        city = attrs.get('city')
        state = attrs.get('state')

        if city and state and city.state_id != state.id:
            raise serializers.ValidationError({
                'city': 'A cidade informada não pertence ao estado selecionado.'
            })

        return attrs

    def validate_zip_code(self, value):
        if not Ceps.objects.filter(cep=int(value)).exists():
            raise serializers.ValidationError(
                'O CEP informado não existe na base de endereços.'
            )

        return value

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
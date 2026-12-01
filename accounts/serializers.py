
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User
from addresses.models import Ceps, Cities, States


def validate_cpf_value(cpf):
    cpf = "".join(filter(str.isdigit, cpf))

    if len(cpf) != 11 or cpf == cpf[0] * 11:
        raise serializers.ValidationError("CPF inválido.")

    total = sum(
        int(cpf[i]) * (10 - i)
        for i in range(9)
    )

    digit_1 = (total * 10) % 11

    if digit_1 == 10:
        digit_1 = 0

    if digit_1 != int(cpf[9]):
        raise serializers.ValidationError("CPF inválido.")

    total = sum(
        int(cpf[i]) * (11 - i)
        for i in range(10)
    )

    digit_2 = (total * 10) % 11

    if digit_2 == 10:
        digit_2 = 0

    if digit_2 != int(cpf[10]):
        raise serializers.ValidationError("CPF inválido.")

    return cpf


class AccountDetailsSerializer(serializers.ModelSerializer):
    city = serializers.SerializerMethodField()
    state = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "name",
            "email",
            "cpf",
            "birth_date",
            "phone",
            "zip_code",
            "address",
            "city",
            "state",
        ]

    def get_city(self, obj):
        return obj.city.name if obj.city else ""

    def get_state(self, obj):
        return obj.state.name if obj.state else ""


class LoginSerializer(serializers.Serializer):
    cpf = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True)

    def validate_cpf(self, value):
        return validate_cpf_value(value)

    def validate(self, attrs):
        cpf = attrs.get("cpf")
        password = attrs.get("password")

        user = User.objects.filter(cpf=cpf).first()

        if not user or not user.check_password(password):
            raise serializers.ValidationError(
                "CPF ou senha incorretos."
            )

        if not user.is_active:
            raise serializers.ValidationError(
                "Esta conta está desativada."
            )

        refresh = RefreshToken.for_user(user)

        refresh["details"] = AccountDetailsSerializer(user).data

        attrs["tokens"] = {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }

        return attrs


class UserSerializer(serializers.ModelSerializer):
    name = serializers.CharField(
        required=True,
        max_length=255,
        trim_whitespace=True,
    )

    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    birth_date = serializers.DateField(required=True)

    city = serializers.PrimaryKeyRelatedField(
        queryset=Cities.objects.all(),
        required=False,
        allow_null=True,
    )

    state = serializers.PrimaryKeyRelatedField(
        queryset=States.objects.all(),
        required=False,
        allow_null=True,
    )

    zip_code = serializers.RegexField(
        regex=r"^\d{8}$",
        max_length=8,
        min_length=8,
    )

    def validate_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Informe seu nome."
            )

        return value

    def validate_cpf(self, value):
        return validate_cpf_value(value)

    def validate(self, attrs):
        city = attrs.get("city")
        state = attrs.get("state")

        if city and state and city.state_id != state.id:
            raise serializers.ValidationError({
                "city": (
                    "A cidade informada não pertence "
                    "ao estado selecionado."
                )
            })

        return attrs

    def validate_zip_code(self, value):
        if not Ceps.objects.filter(cep=int(value)).exists():
            raise serializers.ValidationError(
                "O CEP informado não existe na base de endereços."
            )

        return value

    def create(self, validated_data):
        # Username interno gerado automaticamente.
        # O CPF continua sendo o identificador de login.
        cpf = validated_data["cpf"]

        validated_data.pop("username", None)

        return User.objects.create_user(
            username=cpf,
            **validated_data,
        )

    class Meta:
        model = User
        fields = [
            "name",
            "password",
            "birth_date",
            "email",
            "phone",
            "cpf",
            "address",
            "city",
            "state",
            "zip_code",
        ]

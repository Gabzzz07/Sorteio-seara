from django.core.cache import cache

from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response

from accounts.models import User
from accounts.serializers import (
    LoginSerializer,
    UserSerializer,
    AccountDetailsSerializer,
)
from accounts.services import send_email

from addresses.models import Ceps


class LoginAPIView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response(
            serializer.validated_data["tokens"],
            status=status.HTTP_200_OK
        )


class UserAPIView(generics.ListCreateAPIView):
    serializer_class = UserSerializer
    queryset = User.objects.all()
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_permissions(self):
        if self.request.method == "POST":
            return [AllowAny()]

        return [IsAuthenticated()]

    def list(self, request, *args, **kwargs):
        cache_key = "users:list"

        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        serializer = self.get_serializer(
            self.get_queryset(),
            many=True
        )

        cache.set(
            cache_key,
            serializer.data,
            timeout=300
        )

        return Response(serializer.data)

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        send_email(
            "Welcome to our site!",
            "testing@bootcamp.com",
            [user.email],
            "welcome.html",
            {
                "email": user.email
            },
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )


# Retorna os dados do usuário autenticado.
class CurrentUserAPIView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AccountDetailsSerializer

    def get(self, request):
        serializer = self.get_serializer(request.user)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


class UserDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer
    queryset = User.objects.all()
    lookup_field = "id"

    def get_serializer_class(self):
        if self.request.method == "GET":
            return AccountDetailsSerializer

        return UserSerializer

    def retrieve(self, request, *args, **kwargs):
        user_id = kwargs.get(self.lookup_field)
        cache_key = f"user:{user_id}"

        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        serializer = self.get_serializer(self.get_object())

        cache.set(
            cache_key,
            serializer.data,
            timeout=300
        )

        return Response(serializer.data)


class ValidateCepAPIView(generics.GenericAPIView):
    permission_classes = [AllowAny]

    def get(self, request):
        cep = request.query_params.get("cep", "")
        cep = "".join(filter(str.isdigit, cep))

        if len(cep) != 8:
            return Response(
                {
                    "valid": False,
                    "detail": "CEP inválido."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        exists = Ceps.objects.filter(cep=int(cep)).exists()

        return Response({
            "valid": exists,
            "detail": (
                "CEP válido."
                if exists
                else "CEP inválido."
            )
        })
from django.core.cache import cache

from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response

from accounts.models import User
from accounts.serializers import LoginSerializer, UserSerializer
from accounts.services import send_email


class LoginAPIView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response(
            serializer.validated_data['tokens'],
            status=status.HTTP_200_OK
        )


class UserAPIView(generics.ListCreateAPIView):
    serializer_class = UserSerializer
    queryset = User.objects.all()
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_permissions(self):
        # POST é público; GET exige autenticação
        if self.request.method == 'POST':
            return [AllowAny()]

        return [IsAuthenticated()]

    def list(self, request, *args, **kwargs):
        cache_key = 'users:list'

        # Primeiro tenta buscar a lista no Redis.
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        # Cache vazio → consulta o banco e salva o resultado.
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

        # O signal do User limpa o cache da lista automaticamente.

        send_email(
            'Welcome to our site!',
            'testing@bootcamp.com',
            [user.email],
            'welcome.html',
            {
                'email': user.email
            },
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )


class UserDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer
    queryset = User.objects.all()
    lookup_field = 'id'

    def retrieve(self, request, *args, **kwargs):
        user_id = kwargs.get(self.lookup_field)
        cache_key = f'user:{user_id}'

        # Primeiro tenta encontrar o usuário no Redis.
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        # Cache vazio → consulta o PostgreSQL.
        serializer = self.get_serializer(self.get_object())

        cache.set(
            cache_key,
            serializer.data,
            timeout=300
        )

        return Response(serializer.data)

    # Não precisamos sobrescrever update/delete.
    # O post_save/post_delete do signals.py
    # já limpa os caches relacionados ao usuário.
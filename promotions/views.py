from django.core.cache import cache
from django.db import transaction
import django_rq

from rest_framework import generics, status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Invoice, LuckyNumber, Promotion
from .serializers import (
    InvoiceSerializer,
    LuckyNumberSerializer,
    PromotionSerializer,
)
from .tasks import generate_lucky_numbers


class PromotionListView(generics.ListAPIView):
    """Lista as promoções ativas."""
    permission_classes = [IsAuthenticated]
    serializer_class = PromotionSerializer

    def get_queryset(self):
        return Promotion.objects.filter(active=True)

    def list(self, request, *args, **kwargs):
        cache_key = "promotions:active"

        # Primeiro tenta buscar no Redis.
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        # Se não encontrou, busca no banco e salva no cache.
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


class LuckyNumberListView(generics.ListAPIView):
    """Lista todos os números da sorte do usuário autenticado."""
    permission_classes = [IsAuthenticated]
    serializer_class = LuckyNumberSerializer

    def get_queryset(self):
        return LuckyNumber.objects.filter(
            user=self.request.user
        )

    def list(self, request, *args, **kwargs):
        cache_key = f"lucky_numbers:user:{request.user.id}"

        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        queryset = self.get_queryset()
        serializer = self.get_serializer(
            queryset,
            many=True
        )

        cache.set(
            cache_key,
            serializer.data,
            timeout=300
        )

        return Response(serializer.data)


class InvoiceCreateAPIView(generics.CreateAPIView):
    """Cadastra a nota fiscal e coloca a geração dos Lucky Numbers na fila."""
    permission_classes = [IsAuthenticated]
    serializer_class = InvoiceSerializer

    # Aceita JSON e também multipart/form-data para upload da imagem.
    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser,
    ]

    def create(self, request, *args, **kwargs):
        # 1. Cria a nota fiscal vinculada ao usuário.
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        invoice = serializer.save(
            user=request.user
        )

        # 2. Busca a promoção ativa.
        promotion = Promotion.objects.filter(
            active=True
        ).first()

        if not promotion:
            return Response(
                {
                    "error": "Nenhuma promoção ativa encontrada."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 3. Coloca a geração dos Lucky Numbers na fila do Redis/RQ.
        transaction.on_commit(
            lambda: django_rq.get_queue('default').enqueue(
                generate_lucky_numbers,
                invoice.id,
                promotion.id,
            )
        )

        # 4. Retorna a invoice criada.
        response_serializer = InvoiceSerializer(invoice)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )
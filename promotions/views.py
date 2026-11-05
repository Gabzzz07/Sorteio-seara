
from django.core.cache import cache
from django.db import transaction
import django_rq

from rest_framework import generics, status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Invoice, LuckyNumber, Product, Promotion
from .serializers import (
    InvoiceSerializer,
    LuckyNumberSerializer,
    ProductSerializer,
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


class InvoiceCreateAPIView(generics.ListCreateAPIView):
    """Lista e cadastra notas fiscais do usuário autenticado."""

    permission_classes = [IsAuthenticated]
    serializer_class = InvoiceSerializer

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser,
    ]

    def get_queryset(self):
        return (
            Invoice.objects
            .filter(user=self.request.user)
            .prefetch_related(
                'items',
                'items__product',
                'numbers'
            )
            .order_by('-created_at')
        )

    def create(self, request, *args, **kwargs):
        # 1. Valida os dados enviados.
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 2. Verifica se existe uma promoção ativa.
        promotion = Promotion.objects.filter(active=True).first()

        if not promotion:
            return Response(
                {
                    "error": "Nenhuma promoção ativa encontrada."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 3. Salva a nota vinculada ao usuário autenticado.
        invoice = serializer.save(user=request.user)

        # 4. Coloca a geração dos números da sorte na fila.
        transaction.on_commit(
            lambda: django_rq.get_queue('default').enqueue(
                generate_lucky_numbers,
                invoice.id,
                promotion.id,
            )
        )

        # 5. Retorna a nota criada.
        response_serializer = self.get_serializer(invoice)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )


class ProductListView(generics.ListAPIView):
    """Lista os produtos cadastrados."""
    permission_classes = [IsAuthenticated]
    serializer_class = ProductSerializer
    queryset = Product.objects.all()

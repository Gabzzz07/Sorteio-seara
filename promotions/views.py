from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Coupon, Invoice, LuckyNumber, Promotion
from .serializers import (
    CouponSerializer,
    InvoiceSerializer,
    LuckyNumberSerializer,
)
from .services import process_invoice_and_generate_coupon


class LuckyNumberListView(generics.ListAPIView):
    """Lista todos os números da sorte do usuário autenticado."""
    permission_classes = [IsAuthenticated]
    serializer_class = LuckyNumberSerializer

    def get_queryset(self):
        return LuckyNumber.objects.filter(user=self.request.user)


class InvoiceCreateAPIView(generics.CreateAPIView):
    """Cadastra a Nota Fiscal e gera automaticamente os números da sorte do usuário."""
    permission_classes = [IsAuthenticated]
    serializer_class = InvoiceSerializer

    def create(self, request, *args, **kwargs):
        # 1. Valida e salva a Nota Fiscal vinculada ao usuário logado
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        invoice = serializer.save(user=request.user)

        # 2. Busca a promoção ativa
        promotion = Promotion.objects.filter(active=True).first()
        if not promotion:
            return Response(
                {"error": "Nenhuma promoção ativa encontrada."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 3. Processa os aceleradores e gera os Lucky Numbers (XX.YYYYYYYYYY)
        coupon = process_invoice_and_generate_coupon(
            invoice_id=invoice.id, promotion=promotion
        )

        # 4. Retorna os dados do cupom criado
        response_serializer = CouponSerializer(coupon)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class CouponListView(generics.ListAPIView):
    """Lista todos os cupons do usuário autenticado."""
    permission_classes = [IsAuthenticated]
    serializer_class = CouponSerializer

    def get_queryset(self):
        return Coupon.objects.filter(user=self.request.user)
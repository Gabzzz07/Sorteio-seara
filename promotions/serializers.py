from rest_framework import serializers
from .models import Coupon, Invoice, InvoiceItem, LuckyNumber, Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'code', 'is_accelerator', 'multiplier']


class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = ['product', 'quantity', 'unit_price']


class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True)

    class Meta:
        model = Invoice
        fields = ['id', 'invoice_number', 'items', 'created_at']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        # Cria a nota fiscal vinculando ao usuário
        invoice = Invoice.objects.create(**validated_data)

        # Cria os itens da nota fiscal
        for item_data in items_data:
            InvoiceItem.objects.create(invoice=invoice, **item_data)

        return invoice


class LuckyNumberSerializer(serializers.ModelSerializer):
    class Meta:
        model = LuckyNumber
        fields = ['id', 'number', 'created_at']


class CouponSerializer(serializers.ModelSerializer):
    # Retorna a lista detalhada de números da sorte no formato XX.YYYYYYYYYY
    numbers = LuckyNumberSerializer(many=True, read_only=True)

    class Meta:
        model = Coupon
        fields = [
            'id',
            'coupon_code',
            'number_quantity',
            'numbers',
            'created_at',
        ]
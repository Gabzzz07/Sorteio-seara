
import json

from rest_framework import serializers

from .models import (
    Invoice,
    InvoiceItem,
    LuckyNumber,
    Product,
    Promotion,
)


class PromotionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Promotion
        fields = [
            'id',
            'name',
            'current_batch',
            'max_series',
            'active',
        ]


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'code',
            'is_accelerator',
            'multiplier',
        ]


class InvoiceItemSerializer(serializers.ModelSerializer):
    unit_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False,
        default=0,
    )

    product_name = serializers.CharField(
        source='product.name',
        read_only=True,
    )

    class Meta:
        model = InvoiceItem
        fields = [
            'product',
            'product_name',
            'quantity',
            'unit_price',
        ]


class LuckyNumberSerializer(serializers.ModelSerializer):
    class Meta:
        model = LuckyNumber
        fields = [
            'id',
            'number',
            'created_at',
        ]


class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True)

    numbers = LuckyNumberSerializer(
        many=True,
        read_only=True
    )

    image_url = serializers.SerializerMethodField()

    cnpj = serializers.CharField(
        max_length=18,
        required=True
    )

    purchase_date = serializers.DateField(
        required=True,
        input_formats=['%Y-%m-%d']
    )

    class Meta:
        model = Invoice
        fields = [
            'id',
            'cnpj',
            'purchase_date',
            'invoice_number',
            'coupon_code',
            'number_quantity',
            'image',
            'image_url',
            'items',
            'numbers',
            'created_at',
        ]

        read_only_fields = [
            'coupon_code',
            'number_quantity',
            'numbers',
            'image_url',
        ]

    def to_internal_value(self, data):
        # Converte o QueryDict do multipart/form-data
        # para um dicionário normal.
        if hasattr(data, 'lists'):
            data = {
                key: values[-1]
                for key, values in data.lists()
            }
        else:
            data = data.copy()

        # No form-data, items chega como uma string JSON.
        items = data.get('items')

        if isinstance(items, str):
            try:
                data['items'] = json.loads(items)
            except json.JSONDecodeError:
                raise serializers.ValidationError({
                    'items': 'Envie os itens como JSON válido.'
                })

        return super().to_internal_value(data)

    def create(self, validated_data):
        items_data = validated_data.pop('items')

        invoice = Invoice.objects.create(**validated_data)

        for item_data in items_data:
            InvoiceItem.objects.create(
                invoice=invoice,
                **item_data
            )

        return invoice

    def get_image_url(self, obj):
        if not obj.image:
            return None

        return obj.image.url

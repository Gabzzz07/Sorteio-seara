from django.contrib import admin

from .models import (
    Promotion,
    LuckyNumber,
    Product,
    Invoice,
    InvoiceItem,
)


@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'current_batch',
        'max_series',
        'active',
    )


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'code',
        'is_accelerator',
        'multiplier',
    )


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = (
        'invoice_number',
        'coupon_code',
        'number_quantity',
        'user',
        'created_at',
    )


@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    list_display = (
        'invoice',
        'product',
        'quantity',
        'unit_price',
    )


@admin.register(LuckyNumber)
class LuckyNumberAdmin(admin.ModelAdmin):
    list_display = (
        'number',
        'invoice',
        'user',
        'created_at',
    )

from django.db import models
from django.conf import settings
from core.storages import CupomStorage


class Promotion(models.Model):
    name = models.CharField(max_length=100)

    max_batch = models.IntegerField(default=99)
    current_batch = models.IntegerField(default=0)
    max_series = models.IntegerField(default=99999999)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Invoice(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='invoices'
    )

    invoice_number = models.CharField(
        max_length=50,
        unique=True
    )

    cnpj = models.CharField(
        max_length=18,
        null=True,
        blank=True
    )

    purchase_date = models.DateField(
        null=True,
        blank=True
    )

    coupon_code = models.CharField(
        max_length=50,
        unique=True,
        null=True,
        blank=True
    )

    number_quantity = models.IntegerField(default=1)

    image = models.ImageField(
        storage=CupomStorage(),
        upload_to='coupons/',
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Invoice #{self.invoice_number}"


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        'Product',
        on_delete=models.CASCADE,
        related_name='invoice_items'
    )

    quantity = models.IntegerField(default=1)

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return f"{self.quantity}x {self.product.name}"


class LuckyNumber(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='lucky_numbers'
    )

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name='numbers',
        null=True,
        blank=True
    )

    number = models.CharField(
        max_length=30,
        unique=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.number} - Invoice #{self.invoice_id}"


class Product(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    is_accelerator = models.BooleanField(default=False)
    multiplier = models.IntegerField(default=1)

    def __str__(self):
        return (
            f"{self.name} "
            f"{'(Acelerador)' if self.is_accelerator else ''}"
        )

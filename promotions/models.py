from django.db import models
from django.conf import settings

class Promotion(models.Model):
    name = models.CharField(max_length=100)
    current_batch = models.IntegerField(default=0)
    max_series = models.IntegerField(default=99999)  # Maximum series limit (e.g., 0 to 99999)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Coupon(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='coupons')
    promotion = models.ForeignKey(Promotion, on_delete=models.CASCADE, related_name='coupons')
    invoice = models.ForeignKey('Invoice', on_delete=models.CASCADE, related_name='coupons', null=True, blank=True)
    coupon_code = models.CharField(max_length=50)
    number_quantity = models.IntegerField(default=1)  # Requested quantity
    created_at = models.DateTimeField(auto_now_add=True)

class LuckyNumber(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lucky_numbers')
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='numbers')
    number = models.CharField(max_length=30, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.number} - Coupon #{self.coupon_id}"

class Product(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    is_accelerator = models.BooleanField(default=False) # Identifica se o produto acelera
    multiplier = models.IntegerField(default=1)         # Ex: 2 para dobrar, 3 para triplicar

    def __str__(self):
        return f"{self.name} {'(Acelerador)' if self.is_accelerator else ''}"
class Invoice(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='invoices')
    invoice_number = models.CharField(max_length=50, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Invoice #{self.invoice_number}"
class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='invoice_items')
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity}x {self.product.name}"
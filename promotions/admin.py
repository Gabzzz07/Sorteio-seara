from django.contrib import admin
from .models import Promotion, Coupon, LuckyNumber, Product, Invoice, InvoiceItem

admin.site.register(Promotion)
admin.site.register(Coupon)
admin.site.register(LuckyNumber)
admin.site.register(Product)
admin.site.register(Invoice)
admin.site.register(InvoiceItem)

# Register your models here.

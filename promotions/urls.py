from django.urls import path
from .views import CouponListView, InvoiceCreateAPIView, LuckyNumberListView

urlpatterns = [
    path(
        'lucky-numbers/',
        LuckyNumberListView.as_view(),
        name='lucky_number_list',
    ),
    path('invoices/', InvoiceCreateAPIView.as_view(), name='invoice_create'),
    path('coupons/', CouponListView.as_view(), name='coupon_list'),
]
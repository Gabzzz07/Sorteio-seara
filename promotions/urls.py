from django.urls import path

from .views import (
    InvoiceCreateAPIView,
    LuckyNumberListView,
    ProductListView,
    PromotionListView,
)

urlpatterns = [
    path(
        'promotions/',
        PromotionListView.as_view(),
        name='promotion_list',
    ),
    path(
        'products/',
        ProductListView.as_view(),
        name='product_list',
    ),
    path(
        'invoices/',
        InvoiceCreateAPIView.as_view(),
        name='invoice_create',
    ),
    path(
        'lucky-numbers/',
        LuckyNumberListView.as_view(),
        name='lucky_number_list',
    ),
]
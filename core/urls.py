from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('accounts.urls')),
    path('api/promotions/', include('promotions.urls')),
    path('api/wcmtpolitics/', include('wcmtpolitics.urls')),
    path('api/addresses/', include('addresses.urls')),
]
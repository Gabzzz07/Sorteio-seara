from django.urls import path
from accounts.views import LoginAPIView, UserAPIView, UserDetailAPIView
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('login/', LoginAPIView.as_view(), name='login'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    path('users/', UserAPIView.as_view(), name='user_list_create'),
    path('users/<int:id>/', UserDetailAPIView.as_view(), name='user_detail'),
]
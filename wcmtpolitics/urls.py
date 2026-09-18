from django.urls import path
from .views import FAQListView, CurrentPrivacyPolicyView, CurrentRulesView

app_name = 'wcmtpolitics'

urlpatterns = [
    path('faq/', FAQListView.as_view(), name='faq_list'),
    path('privacy-policy/', CurrentPrivacyPolicyView.as_view(), name='privacy_policy'),
    path('rules/', CurrentRulesView.as_view(), name='rules'),
]
from django.urls import path

from .views import (
    FAQListView,
    FAQImageView,
    CurrentPrivacyPolicyView,
    PrivacyPolicyDownloadView,
    CurrentRulesView,
    RulesDownloadView,
)

urlpatterns = [
    path(
        "faqs/",
        FAQListView.as_view(),
        name="faq_list",
    ),
    path(
        "faqs/<int:pk>/image/",
        FAQImageView.as_view(),
        name="faq_image",
    ),

    path(
        "privacy-policy/",
        CurrentPrivacyPolicyView.as_view(),
        name="current_privacy_policy",
    ),
    path(
        "privacy-policy/download/",
        PrivacyPolicyDownloadView.as_view(),
        name="privacy_policy_download",
    ),

    path(
        "rules/",
        CurrentRulesView.as_view(),
        name="current_rules",
    ),
    path(
        "rules/download/",
        RulesDownloadView.as_view(),
        name="rules_download",
    ),
]
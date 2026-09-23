from django.http import FileResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import FAQ, PrivacyPolicy, Rules
from .serializers import FAQSerializer, PrivacyPolicySerializer, RulesSerializer


def serve_file(file, content_type, filename=None):
    if not file:
        return Response(
            {"error": "Arquivo não disponível."},
            status=404
        )

    return FileResponse(
        file.open("rb"),
        content_type=content_type,
        as_attachment=False,
        filename=filename
    )


class FAQListView(generics.ListAPIView):
    queryset = FAQ.objects.filter(is_active=True)
    serializer_class = FAQSerializer
    permission_classes = [AllowAny]


class FAQImageView(generics.GenericAPIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        faq = get_object_or_404(FAQ, pk=pk, is_active=True)
        return serve_file(faq.image, "image/*")


class CurrentPrivacyPolicyView(generics.RetrieveAPIView):
    serializer_class = PrivacyPolicySerializer
    permission_classes = [AllowAny]

    def get_object(self):
        return get_object_or_404(
            PrivacyPolicy,
            is_current=True
        )


class PrivacyPolicyImageView(generics.GenericAPIView):
    permission_classes = [AllowAny]

    def get(self, request):
        policy = get_object_or_404(
            PrivacyPolicy,
            is_current=True
        )
        return serve_file(policy.image, "image/*")


class CurrentRulesView(generics.RetrieveAPIView):
    serializer_class = RulesSerializer
    permission_classes = [AllowAny]

    def get_object(self):
        return get_object_or_404(Rules, is_current=True)


class RulesDownloadView(generics.GenericAPIView):
    permission_classes = [AllowAny]

    def get(self, request):
        rules = get_object_or_404(Rules, is_current=True)

        return serve_file(
            rules.pdf,
            "application/pdf",
            f"regulamento-v{rules.version}.pdf"
        )
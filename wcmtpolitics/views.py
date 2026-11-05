from django.core.cache import cache
from django.core.files.storage import default_storage
from django.http import FileResponse
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import FAQ, PrivacyPolicy, Rules
from .serializers import FAQSerializer, PrivacyPolicySerializer, RulesSerializer


def serve_file(file_name, content_type, filename=None):
    if not file_name or not default_storage.exists(file_name):
        return Response(
            {"error": "Arquivo não disponível."},
            status=status.HTTP_404_NOT_FOUND
        )

    return FileResponse(
        default_storage.open(file_name, "rb"),
        content_type=content_type,
        as_attachment=False,
        filename=filename
    )


class FAQListView(generics.ListAPIView):
    queryset = FAQ.objects.filter(is_active=True)
    serializer_class = FAQSerializer
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        cache_key = "faq:list"
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        serializer = self.get_serializer(
            self.get_queryset(),
            many=True
        )

        cache.set(cache_key, serializer.data, 300)
        return Response(serializer.data)


class FAQImageView(generics.GenericAPIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        cache_key = f"faq:image:{pk}"
        file_name = cache.get(cache_key)

        if file_name is None:
            faq = get_object_or_404(
                FAQ,
                pk=pk,
                is_active=True
            )

            if not faq.image:
                return Response(
                    {"error": "Arquivo não disponível."},
                    status=status.HTTP_404_NOT_FOUND
                )

            file_name = faq.image.name
            cache.set(cache_key, file_name, 300)

        return serve_file(file_name, "image/*")


class CurrentPrivacyPolicyView(generics.RetrieveAPIView):
    serializer_class = PrivacyPolicySerializer
    permission_classes = [AllowAny]

    def retrieve(self, request, *args, **kwargs):
        cache_key = "privacy_policy:current"
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        serializer = self.get_serializer(self.get_object())
        cache.set(cache_key, serializer.data, 300)

        return Response(serializer.data)

    def get_object(self):
        return get_object_or_404(
            PrivacyPolicy,
            is_current=True
        )


class PrivacyPolicyImageView(generics.GenericAPIView):
    permission_classes = [AllowAny]

    def get(self, request):
        cache_key = "privacy_policy:current:image"
        file_name = cache.get(cache_key)

        if file_name is None:
            policy = get_object_or_404(
                PrivacyPolicy,
                is_current=True
            )

            if not policy.image:
                return Response(
                    {"error": "Arquivo não disponível."},
                    status=status.HTTP_404_NOT_FOUND
                )

            file_name = policy.image.name
            cache.set(cache_key, file_name, 300)

        return serve_file(file_name, "image/*")


class CurrentRulesView(generics.RetrieveAPIView):
    serializer_class = RulesSerializer
    permission_classes = [AllowAny]

    def retrieve(self, request, *args, **kwargs):
        cache_key = "rules:current"
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        serializer = self.get_serializer(self.get_object())
        cache.set(cache_key, serializer.data, 300)

        return Response(serializer.data)

    def get_object(self):
        return get_object_or_404(
            Rules,
            is_current=True
        )


class RulesDownloadView(generics.GenericAPIView):
    permission_classes = [AllowAny]

    def get(self, request):
        cache_key = "rules:current:pdf"
        cached_file = cache.get(cache_key)

        if cached_file is None:
            rules = get_object_or_404(
                Rules,
                is_current=True
            )

            if not rules.pdf:
                return Response(
                    {"error": "Arquivo não disponível."},
                    status=status.HTTP_404_NOT_FOUND
                )

            cached_file = {
                "file_name": rules.pdf.name,
                "filename": f"regulamento-v{rules.version}.pdf",
            }

            cache.set(cache_key, cached_file, 300)

        return serve_file(
            cached_file["file_name"],
            "application/pdf",
            cached_file["filename"]
        )

class PrivacyPolicyDownloadView(generics.GenericAPIView):
    permission_classes = [AllowAny]

    def get(self, request):
        cache_key = "privacy_policy:current:pdf"
        cached_file = cache.get(cache_key)

        if cached_file is None:
            policy = get_object_or_404(
                PrivacyPolicy,
                is_current=True
            )

            if not policy.pdf:
                return Response(
                    {"error": "Arquivo não disponível."},
                    status=status.HTTP_404_NOT_FOUND
                )

            cached_file = {
                "file_name": policy.pdf.name,
                "filename": f"politica-de-privacidade-v{policy.version}.pdf",
            }

            cache.set(cache_key, cached_file, 300)

        return serve_file(
            cached_file["file_name"],
            "application/pdf",
            cached_file["filename"]
        )
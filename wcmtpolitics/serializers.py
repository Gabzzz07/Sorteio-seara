from rest_framework import serializers

from .models import FAQ, PrivacyPolicy, Rules


class FAQSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = FAQ
        fields = ["id", "question", "answer", "image_url", "order"]

    def get_image_url(self, obj):
        if not obj.image:
            return None

        path = f"/api/wcmtpolitics/faqs/{obj.id}/image/"
        request = self.context.get("request")

        return request.build_absolute_uri(path) if request else path


class PrivacyPolicySerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = PrivacyPolicy
        fields = ["id", "version", "content", "image_url", "effective_date"]

    def get_image_url(self, obj):
        if not obj.image:
            return None

        path = "/api/wcmtpolitics/privacy-policy/image/"
        request = self.context.get("request")

        return request.build_absolute_uri(path) if request else path


class RulesSerializer(serializers.ModelSerializer):
    pdf_url = serializers.SerializerMethodField()

    class Meta:
        model = Rules
        fields = ["id", "version", "pdf_url", "effective_date"]

    def get_pdf_url(self, obj):
        if not obj.pdf:
            return None

        path = "/api/wcmtpolitics/rules/download/"
        request = self.context.get("request")

        return request.build_absolute_uri(path) if request else path
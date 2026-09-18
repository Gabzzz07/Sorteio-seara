from rest_framework import serializers
from .models import FAQ, PrivacyPolicy, Rules


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer', 'order']


class PrivacyPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = PrivacyPolicy
        fields = ['id', 'version', 'content', 'effective_date']


class RulesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rules
        fields = ['id', 'version', 'content', 'effective_date']
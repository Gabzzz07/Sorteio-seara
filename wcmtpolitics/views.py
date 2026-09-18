from rest_framework import generics
from .models import FAQ, PrivacyPolicy, Rules
from .serializers import FAQSerializer, PrivacyPolicySerializer, RulesSerializer


class FAQListView(generics.ListAPIView):
    queryset = FAQ.objects.filter(is_active=True)
    serializer_class = FAQSerializer


class CurrentPrivacyPolicyView(generics.RetrieveAPIView):
    serializer_class = PrivacyPolicySerializer

    def get_object(self):
        return PrivacyPolicy.objects.get(is_current=True)


class CurrentRulesView(generics.RetrieveAPIView):
    serializer_class = RulesSerializer

    def get_object(self):
        return Rules.objects.get(is_current=True)
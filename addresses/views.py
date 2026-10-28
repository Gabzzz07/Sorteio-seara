
from rest_framework import generics
from rest_framework.permissions import AllowAny

from .models import Cities, States
from .serializers import CitySerializer, StateSerializer


class StateListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    queryset = States.objects.all()
    serializer_class = StateSerializer


class CityListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = CitySerializer

    def get_queryset(self):
        state_id = self.request.query_params.get('state')

        return Cities.objects.filter(state_id=state_id)

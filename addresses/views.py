from rest_framework import generics

from .models import Cities, States
from .serializers import CitySerializer, StateSerializer


class StateListView(generics.ListAPIView):
    queryset = States.objects.all()
    serializer_class = StateSerializer


class CityListView(generics.ListAPIView):
    serializer_class = CitySerializer

    def get_queryset(self):
        state_id = self.request.query_params.get('state')

        return Cities.objects.filter(state_id=state_id)
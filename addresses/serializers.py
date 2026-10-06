from rest_framework import serializers

from .models import Cities, States


class StateSerializer(serializers.ModelSerializer):
    class Meta:
        model = States
        fields = ['id', 'name', 'uf']


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Cities
        fields = ['id', 'name']
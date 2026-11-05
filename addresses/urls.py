from django.urls import path

from .views import CityListView, StateListView

urlpatterns = [
    path('states', StateListView.as_view()),
    path('states/', StateListView.as_view()),

    path('cities', CityListView.as_view()),
    path('cities/', CityListView.as_view()),
]
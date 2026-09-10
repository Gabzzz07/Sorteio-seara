from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from accounts.serializers import LoginSerializer, UserSerializer
from accounts.models import Usuario
from accounts.services import send_email

class LoginAPIView(generics.GenericAPIView):
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data['tokens'], status=status.HTTP_200_OK)

class UserAPIView(generics.ListCreateAPIView):
    serializer_class = UserSerializer
    queryset = Usuario.objects.all()

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        send_email(
            'Bem vindo ao nosso site!',
            "testing@bootcamp.com",
            [user.email],
            "welcome.html",
            {"email": user.email}
            )

        return Response(None, status=status.HTTP_201_CREATED)

class UserDetailAPIView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    queryset = Usuario.objects.all()
    lookup_field = 'id'
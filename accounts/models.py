from django.contrib.auth.models import AbstractUser
from django.db import models

#campos adicionais para o modelo de usuário (:
class Usuario(AbstractUser):
    nome = models.CharField(max_length=100, blank=True)
    sobrenome = models.CharField(max_length=100, blank=True)
    telefone = models.CharField(max_length=20, blank=True)
    cpf = models.CharField(max_length=14, unique=True)

    endereco = models.CharField(max_length=255, blank=True)
    cidade = models.CharField(max_length=100, blank=True)
    estado = models.CharField(max_length=100, blank=True)
    cep = models.CharField(max_length=8, blank=True)
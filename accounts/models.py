from django.contrib.auth.models import AbstractUser
from django.db import models

# additional fields for the user model (:
class User(AbstractUser):
    phone = models.CharField(max_length=20, blank=True)
    cpf = models.CharField(max_length=14, unique=True)

    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    zip_code = models.CharField(max_length=8, blank=True, null=True)
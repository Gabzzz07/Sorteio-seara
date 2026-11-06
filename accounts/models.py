from django.contrib.auth.models import AbstractUser
from django.db import models

from addresses.models import Cities, States


class User(AbstractUser):
    name = models.CharField(
        max_length=255,
        blank=True,
        default=""
    )

    phone = models.CharField(max_length=20)

    cpf = models.CharField(
        max_length=14,
        unique=True
    )

    address = models.CharField(max_length=255)

    city = models.ForeignKey(
        Cities,
        on_delete=models.DO_NOTHING,
        blank=True,
        null=True,
    )

    state = models.ForeignKey(
        States,
        on_delete=models.DO_NOTHING,
        blank=True,
        null=True,
    )

    zip_code = models.CharField(max_length=8)

    birth_date = models.DateField(
        null=True,
        blank=True
    )
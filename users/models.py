import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    # UUID publico — o ID sequencial interno nunca e exposto na API
    uuid = models.UUIDField(
        'Identificador', unique=True, editable=False, default=uuid.uuid4
    )
    # Email unico usado como USERNAME_FIELD para login
    email = models.EmailField('Email', unique=True)

    # Login via email; username ainda existe mas e opcional no fluxo
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ('username',)

    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'

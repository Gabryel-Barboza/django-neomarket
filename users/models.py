import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.


class User(AbstractUser):
    # ID sequencial internamente para performance de busca
    uuid = models.UUIDField(
        'Identificador', unique=True, editable=False, default=uuid.uuid4
    )
    email = models.EmailField('Email', unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ('username',)

    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'

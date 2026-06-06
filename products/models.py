import uuid

from django.db import models

from users.models import User

# Create your models here.


class Product(models.Model):
    uuid = models.UUIDField('Identificador', unique=True, default=uuid.uuid4)
    owner = models.ForeignKey(
        User,
        verbose_name='Dono do produto',
        related_name='products',
        on_delete=models.CASCADE,
    )

    name = models.CharField('Nome do Produto', max_length=100)
    price = models.DecimalField('Preço do Produto', max_digits=12, decimal_places=2)
    stock = models.IntegerField('Estoque do Produto')
    created_at = models.DateTimeField('Produto adicionado em', auto_now_add=True)

    def __str__(self):
        return f'{self.created_at} : {self.name} : {self.price} : {self.owner}'

    class Meta:
        verbose_name = 'Produto'
        verbose_name_plural = 'Produtos'

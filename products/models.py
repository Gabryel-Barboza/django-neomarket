import uuid

from django.db import models

from users.models import User


class Product(models.Model):
    # UUID como identificador publico do produto na API
    uuid = models.UUIDField('Identificador', unique=True, default=uuid.uuid4)
    # Dono do produto — relacao N:1 com User
    owner = models.ForeignKey(
        User,
        verbose_name='Dono do produto',
        related_name='products',
        on_delete=models.CASCADE,
    )

    name = models.CharField('Nome do Produto', max_length=100)
    price = models.DecimalField('Preço do Produto', max_digits=12, decimal_places=2)
    stock = models.IntegerField('Estoque do Produto')
    created_at = models.DateTimeField('Produto Adicionado em', auto_now_add=True)
    is_active = models.BooleanField('Produto Ativo', default=True)

    def __str__(self):
        return f'{self.created_at} : {self.name} : {self.price} : {self.owner}'

    class Meta:
        verbose_name = 'Produto'
        verbose_name_plural = 'Produtos'

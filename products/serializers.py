from rest_framework import serializers

from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    # Mapeia 'id' do JSON para 'uuid' do model — cliente nunca ve o PK sequencial
    id = serializers.UUIDField(source='uuid', read_only=True)
    # Campo calculado na serializacao (nao existe no banco)
    is_premium = serializers.SerializerMethodField()

    # Impede precos abaixo de R$ 1,00
    def validate_price(self, value: float):
        if value < 1:
            raise serializers.ValidationError(
                'O valor mínimo de um produto deve ser de R$1,00!'
            )
        return value

    # Bloqueia nomes genericos comuns (testes, placeholder, etc.)
    def validate_name(self, value: str):
        common_names = ('teste', 'test', 'product', 'produto', 'produtox')

        if value.lower() in common_names:
            raise serializers.ValidationError(
                f'Nome inválido para o produto, insira algo diferente de {value}'
            )
        return value

    # Produto e premium se o preco ultrapassa R$ 500
    def get_is_premium(self, obj):
        return obj.price > 500

    # Serializa o owner como objeto aninhado {id, username, email}
    def to_representation(self, instance):
        representation = super().to_representation(instance)

        if instance.owner:
            representation['owner'] = {
                'id': instance.owner.id,
                'username': instance.owner.username,
                'email': instance.owner.email,
            }

    class Meta:
        model = Product
        fields = ('id', 'name', 'price', 'is_premium', 'owner')
        # Owner e preenchido automaticamente pela view (usuario logado)
        read_only_fields = (
            'id',
            'owner',
        )

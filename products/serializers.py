from rest_framework import serializers

from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    # Id interno oculto, usa id externo
    id = serializers.UUIDField(source='uuid', read_only=True)
    is_premium = serializers.SerializerMethodField()

    def validate_price(self, value: float):
        if value < 1:
            raise serializers.ValidationError(
                'O valor mínimo de um produto deve ser de R$1,00!'
            )
        return value

    def validate_name(self, value: str):
        common_names = ('teste', 'test', 'product', 'produto', 'produtox')

        if value.lower() in common_names:
            raise serializers.ValidationError(
                f'Nome inválido para o produto, insira algo diferente de {value}'
            )
        return value

    def get_is_premium(self, obj):
        return obj.price > 500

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
        read_only_fields = ('owner',)

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import Product
from .serializers import ProductSerializer


class ProductViewset(ModelViewSet):
    serializer_class = ProductSerializer
    # GET liberado para todos; POST/PUT/DELETE exigem token JWT
    permission_classes = [IsAuthenticatedOrReadOnly]

    # Aplica filtros por search (nome) e min_price antes de retornar
    def get_queryset(self):
        queryset = Product.objects.select_related('owner').filter(is_active=True)

        search_term = self.request.query_params.get('search')
        min_price = self.request.query_params.get('min_price')

        if search_term:
            queryset = queryset.filter(name__icontains=search_term)

        if min_price:
            queryset = queryset.filter(price__gte=min_price)

        return queryset

    # Injeta automaticamente o usuario logado como dono do produto
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    # Soft-delete: desativa o produto em vez de remover do banco
    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()

    # Action customizada: aplica desconto percentual ao preco
    @action(
        detail=True, methods=['post'], permission_classes=[IsAuthenticatedOrReadOnly]
    )
    def apply_discount(self, request, pk=None):
        product = self.get_object()
        discount = request.data.get('discount', 0)

        if discount <= 0 or discount >= 100:
            return Response(
                {'error': 'O percentual de desconto deve estar entre 1% e 100%'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        product.price = product.price * (1 - (discount / 100))
        product.save()

        return Response(
            {
                'message': f'Desconto de {discount}% aplicado!',
                'new_price': product.price,
            },
            status=status.HTTP_200_OK,
        )

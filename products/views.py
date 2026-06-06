from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import Product
from .serializers import ProductSerializer


# Create your views here.
class ProductViewset(ModelViewSet):
    serializer_class = ProductSerializer
    # queryset = Product.objects.all() # limitado por paginação para evitar estouro de memória
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        # Sobrescrever recuperação do queryset com filtros
        queryset = Product.objects.select_related('owner').filter(is_active=True)

        search_term = self.request.query_params.get('search')
        min_price = self.request.query_params.get('min_price')

        if search_term:
            queryset = queryset.filter(name__icontains=search_term)

        if min_price:
            queryset = queryset.filter(price__gte=min_price)

        return queryset

    def perform_create(self, serializer):
        # Antes de salvar, adiciona quem criou o produto automaticamente
        serializer.save(owner=self.request.user)

    def perform_destroy(self, instance):
        # Torna um produto desativado ao invés de deletar
        instance.is_active = False
        instance.save()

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

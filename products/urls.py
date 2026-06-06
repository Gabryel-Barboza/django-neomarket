from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ProductViewset

# Router do DRF gera automaticamente as URLs do CRUD:
#   GET/POST   /products/
#   GET/PUT/PATCH/DELETE /products/{uuid}/
#   POST       /products/{uuid}/apply_discount/
router = DefaultRouter()
router.register(r'products', ProductViewset, basename='products')

urlpatterns = [
    path('', include(router.urls)),
]

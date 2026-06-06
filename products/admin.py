from django.contrib import admin

from .models import Product

admin.register(Product)


class ProductAdmin(admin.ModelAdmin):
    list_display = ('owner', 'name', 'price', 'stock')
    # Evita N+1: busca o owner na mesma query
    list_select_related = ('owner',)
    list_filter = ('price', 'stock')

    search_fields = ('owner__username', 'name')
    ordering = ('created_at',)

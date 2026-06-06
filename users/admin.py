from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .forms import CustomUserChangeForm, CustomUserCreationForm
from .models import User

# Admin do modelo User customizado — usa forms especificos para criacao/edicao

admin.register(User)


class UserAdmin(BaseUserAdmin):
    # Forms adaptados ao User customizado (com email, sem username obrigatorio)
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm

    list_display = ('id', 'username', 'email', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_active')

    search_fields = ('username', 'email')

    ordering = ('date_joined',)

    # Campos exibidos na tela de criar novo usuario no admin
    add_fieldsets = (
        'Novo Usuario',
        {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        },
    )

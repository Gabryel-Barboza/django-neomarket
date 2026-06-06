from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .forms import CustomUserChangeForm, CustomUserCreationForm
from .models import User

# Register your models here.

admin.register(User)


class UserAdmin(BaseUserAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm

    list_display = ('id', 'username', 'email', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_active')

    search_fields = ('username', 'email')

    ordering = ('date_joined',)

    add_fieldsets = (
        'Novo Usuario',
        {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        },
    )

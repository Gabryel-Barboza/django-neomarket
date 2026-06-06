from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import User


# Form de edicao — usa todos os campos do User customizado
class CustomUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = '__all__'


# Form de criacao — apenas username + email; password e gerado pelo Django
class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')



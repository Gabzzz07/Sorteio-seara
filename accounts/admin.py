from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    # Campos extras exibidos na edição de um usuário existente
    fieldsets = UserAdmin.fieldsets + (
        ('Informações Adicionais', {
            'fields': ('cpf', 'phone', 'address', 'city', 'state', 'zip_code')
        }),
    )

    # Campos extras exigidos na criação de um novo usuário pelo admin
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informações Adicionais', {
            'fields': ('cpf', 'phone', 'address', 'city', 'state', 'zip_code')
        }),
    )

    # Exibe os campos extras também na listagem de usuários
    list_display = UserAdmin.list_display + ('cpf', 'phone', 'city')
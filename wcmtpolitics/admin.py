from django.contrib import admin
from .models import FAQ, PrivacyPolicy, Rules


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(PrivacyPolicy)
class PrivacyPolicyAdmin(admin.ModelAdmin):
    list_display = ('version', 'effective_date', 'is_current')


@admin.register(Rules)
class RulesAdmin(admin.ModelAdmin):
    list_display = ('version', 'effective_date', 'is_current')
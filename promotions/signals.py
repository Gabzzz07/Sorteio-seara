from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Invoice, Promotion


@receiver(post_save, sender=Promotion)
def clear_promotion_cache(sender, instance, **kwargs):
    cache.delete('promotions:active')


@receiver(post_delete, sender=Promotion)
def clear_promotion_cache_on_delete(sender, instance, **kwargs):
    cache.delete('promotions:active')


@receiver(post_save, sender=Invoice)
def clear_lucky_numbers_cache(sender, instance, **kwargs):
    transaction.on_commit(
        lambda: cache.delete(
            f'lucky_numbers:user:{instance.user.id}'
        )
    )
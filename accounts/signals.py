from django.core.cache import cache
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import User


@receiver(post_save, sender=User)
def clear_user_cache(sender, instance, **kwargs):
    cache.delete('users:list')
    cache.delete(f'user:{instance.id}')


@receiver(post_delete, sender=User)
def clear_user_cache_on_delete(sender, instance, **kwargs):
    cache.delete('users:list')
    cache.delete(f'user:{instance.id}')
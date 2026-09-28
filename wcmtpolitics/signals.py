from django.core.cache import cache
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import FAQ, PrivacyPolicy, Rules


@receiver(post_save, sender=FAQ)
def clear_faq_cache(sender, instance, **kwargs):
    cache.delete('faq:list')
    cache.delete(f'faq:image:{instance.id}')


@receiver(post_delete, sender=FAQ)
def clear_faq_cache_on_delete(sender, instance, **kwargs):
    cache.delete('faq:list')
    cache.delete(f'faq:image:{instance.id}')


@receiver(post_save, sender=PrivacyPolicy)
def clear_privacy_policy_cache(sender, instance, **kwargs):
    cache.delete('privacy_policy:current')
    cache.delete('privacy_policy:current:image')


@receiver(post_delete, sender=PrivacyPolicy)
def clear_privacy_policy_cache_on_delete(sender, instance, **kwargs):
    cache.delete('privacy_policy:current')
    cache.delete('privacy_policy:current:image')


@receiver(post_save, sender=Rules)
def clear_rules_cache(sender, instance, **kwargs):
    cache.delete('rules:current')
    cache.delete('rules:current:pdf')


@receiver(post_delete, sender=Rules)
def clear_rules_cache_on_delete(sender, instance, **kwargs):
    cache.delete('rules:current')
    cache.delete('rules:current:pdf')
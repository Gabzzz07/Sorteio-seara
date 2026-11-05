
from django.db import models
from core.storages import RulesStorage


class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    image = models.ImageField(
        upload_to='faq/',
        null=True,
        blank=True
    )
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.question


class PrivacyPolicy(models.Model):
    version = models.CharField(max_length=20)
    content = models.TextField()
    pdf = models.FileField(
        storage=RulesStorage(),
        upload_to='privacy-policy/',
        null=True,
        blank=True
    )
    effective_date = models.DateField()
    is_current = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-effective_date']

    def __str__(self):
        return f"Privacy Policy v{self.version}"

    def save(self, *args, **kwargs):
        if self.is_current:
            PrivacyPolicy.objects.exclude(pk=self.pk).update(is_current=False)

        super().save(*args, **kwargs)


class Rules(models.Model):
    version = models.CharField(max_length=20)
    pdf = models.FileField(
        storage=RulesStorage(),
        upload_to='rules/',
        null=True,
        blank=True
    )
    effective_date = models.DateField()
    is_current = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-effective_date']
        verbose_name_plural = 'Rules'

    def __str__(self):
        return f"Rules v{self.version}"

    def save(self, *args, **kwargs):
        if self.is_current:
            Rules.objects.exclude(pk=self.pk).update(is_current=False)

        super().save(*args, **kwargs)

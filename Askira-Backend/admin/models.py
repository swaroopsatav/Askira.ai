from django.db import models
from django.utils.text import slugify
from django.utils import timezone


class StaticPage(models.Model):
    """
    Model for static pages that can be managed by admins.
    """
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    content = models.TextField()
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        verbose_name = 'Static Page'
        verbose_name_plural = 'Static Pages'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)

        if not self.pk:
            self.created_at = timezone.now()
        self.updated_at = timezone.now()

        super().save(*args, **kwargs)

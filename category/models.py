from django.db import models
from django.urls import reverse

# Create your models here.

SEGMENT_CHOICES = [
    ("", "All"),
    ("gents", "Gents"),
    ("ladies", "Ladies"),
    ("children", "Children"),
]


class Category(models.Model):
    category_name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(max_length=255, blank=True)
    cat_image = models.ImageField(upload_to='photos/categories', blank=True)
    segment = models.CharField(max_length=20, choices=SEGMENT_CHOICES, default="", blank=True)

    class Meta:
        verbose_name = 'category'
        verbose_name_plural = 'categories'
        indexes = [
            models.Index(fields=["category_name"]),
        ]

    def get_url(self):
            return reverse('products_by_category', args=[self.slug])

    def __str__(self):
        return self.category_name
    
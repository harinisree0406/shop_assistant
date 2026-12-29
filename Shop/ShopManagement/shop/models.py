from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Shop(models.Model):
    TYPE_CHOICES = [
        ('cake_hub', 'Cake Hub'),
        ('food_hub', 'Food Hub'),
        ('salon', 'Salon'),
        ('grocery', 'Grocery'),
        ('restaurant', 'Restaurant'),
        ('bakery', 'Bakery'),
    ]

    name = models.CharField(max_length=150)
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    distance = models.DecimalField(
        max_digits=5, decimal_places=2,
        validators=[MinValueValidator(0)])
    opening_time = models.TimeField()
    closing_time = models.TimeField()
    rating = models.DecimalField(
        max_digits=2, decimal_places=1,
        validators=[MinValueValidator(0), MaxValueValidator(5)])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.name
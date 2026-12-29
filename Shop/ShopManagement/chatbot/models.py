from django.core.validators import RegexValidator
from django.db import models
from shop.models import Shop


class Item(models.Model):  # a product or a salon service
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE)
    name = models.CharField(max_length=80)
    keyword = models.CharField(max_length=40)
    price = models.PositiveIntegerField()


class Booking(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE)
    item = models.ForeignKey(Item, null=True, blank=True,
                             on_delete=models.CASCADE)
    quantity = models.PositiveSmallIntegerField(default=1)
    note = models.CharField(max_length=200, blank=True)
    name = models.CharField(max_length=80)
    phone = models.CharField(max_length=10, validators=[
        RegexValidator(r'^\d{10}$', 'Enter a 10-digit number')])
    date = models.DateField()
    time = models.TimeField()
    STATUS = [(s, s.title()) for s in
              ('placed', 'accepted', 'ready', 'completed')]
    status = models.CharField(max_length=10, choices=STATUS, default='placed')
    class Meta:
        ordering = ['date', 'time']
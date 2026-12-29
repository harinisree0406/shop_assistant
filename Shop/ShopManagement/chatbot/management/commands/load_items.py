from django.core.management.base import BaseCommand
from chatbot.models import Item
from shop.models import Shop

MENU = {
    'salon': [('Haircut', 150), ('Facial', 500), ('Shaving', 80),
              ('Hair Colour', 600)],
    'cake_hub': [('Birthday Cake 1kg', 600), ('Cup Cake', 50)],
    'bakery': [('Birthday Cake 1kg', 550), ('Bread', 40), ('Puff', 20)],
    'food_hub': [('Chicken Biryani', 180), ('Veg Biryani', 130),
                 ('Dosa', 60)],
    'restaurant': [('Chicken Biryani', 220), ('Meals', 120)],
    'grocery': [('Rice 5kg', 350), ('Milk 1L', 60), ('Sugar 1kg', 50),
                ('Cooking Oil 1L', 160), ('Eggs (12)', 90)],
}


def keyword(name):
    for word in ('biryani', 'birthday cake', 'cup cake', 'hair colour',
                 'rice', 'milk', 'sugar', 'cooking oil', 'egg'):
        if word in name.lower():
            return word
    return name.lower()


class Command(BaseCommand):
    def handle(self, *args, **options):
        for shop in Shop.objects.filter(type__in=MENU):
            for name, price in MENU[shop.type]:
                Item.objects.update_or_create(
                    shop=shop, name=name,
                    defaults={'price': price, 'keyword': keyword(name)})
        self.stdout.write('Items loaded')
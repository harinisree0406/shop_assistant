from django.core.management.base import BaseCommand
from shop.models import Shop

SHOPS = [
    ('Sweet Dreams', 'cake_hub', 5, '08:00', '22:00', '4.5'),
    ('Cake World', 'cake_hub', 8, '09:00', '21:00', '4.2'),
    ('Royal Cakes', 'cake_hub', 12, '08:30', '22:30', '4.7'),
    ('Oven Fresh', 'cake_hub', 18, '09:00', '21:30', '4.3'),
    ('Food Palace', 'food_hub', 6, '10:00', '23:00', '4.4'),
    ('Spice Garden', 'food_hub', 10, '11:00', '22:00', '4.6'),
    ('Hungry Hub', 'food_hub', 15, '09:00', '23:30', '4.1'),
    ('Tasty Corner', 'food_hub', 20, '10:30', '22:30', '4.3'),
    ('Style Studio', 'salon', 7, '09:00', '20:00', '4.5'),
    ('Royal Salon', 'salon', 13, '10:00', '21:00', '4.2'),
    ('Green Leaf Salon', 'salon', 22, '09:30', '20:30', '4.7'),
    ('Trendy Looks', 'salon', 30, '10:00', '21:30', '4.4'),
    ('Fresh Mart', 'grocery', 5, '07:00', '22:00', '4.3'),
    ('Daily Needs', 'grocery', 11, '06:30', '22:30', '4.6'),
    ('Smart Grocery', 'grocery', 25, '08:00', '21:00', '4.1'),
    ('City Supermarket', 'grocery', 40, '09:00', '22:00', '4.5'),
    ('Chennai Bites', 'restaurant', 9, '11:00', '23:00', '4.6'),
    ('Royal Restaurant', 'restaurant', 17, '10:00', '23:30', '4.3'),
    ('Bread Basket', 'bakery', 35, '06:00', '21:00', '4.7'),
    ('Golden Bakery', 'bakery', 50, '07:00', '22:00', '4.4'),
]


class Command(BaseCommand):
    help = 'Load 20 sample shops'

    def handle(self, *args, **options):
        for name, type_, km, opens, closes, rating in SHOPS:
            Shop.objects.update_or_create(
                name=name,
                defaults={
                    'type': type_, 'distance': km,
                    'opening_time': opens, 'closing_time': closes,
                    'rating': rating,
                },
            )
        self.stdout.write(self.style.SUCCESS('20 shops loaded'))
        
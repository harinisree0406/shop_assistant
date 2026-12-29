from datetime import datetime
from django.utils import timezone
from rest_framework import generics, serializers
from rest_framework.permissions import AllowAny

from .chatbot_service import is_open
from .models import Booking

BOOKABLE = ['salon', 'restaurant', 'food_hub', 'bakery', 'cake_hub', 'grocery']


class BookingSerializer(serializers.ModelSerializer):
    shop_name = serializers.CharField(source='shop.name', read_only=True)
    item_name = serializers.CharField(source='item.name', read_only=True)

    class Meta:
        model = Booking
        fields = '__all__'

    def validate(self, data):
        shop = data.get('shop') or getattr(self.instance, 'shop', None)
        date = data.get('date') or getattr(self.instance, 'date', None)
        time = data.get('time') or getattr(self.instance, 'time', None)
        item = data.get('item', getattr(self.instance, 'item', None))

        if not shop or not shop.is_active or shop.type not in BOOKABLE:
            raise serializers.ValidationError('This shop takes no bookings.')

        when = datetime.combine(date, time)
        if when <= timezone.localtime().replace(tzinfo=None):
            raise serializers.ValidationError('Choose a future time.')

        if not is_open(shop, time):
            raise serializers.ValidationError('The shop is closed then.')

        if item and item.shop_id != shop.id:
            raise serializers.ValidationError('Not sold at this shop.')

        if not item and shop.type != 'restaurant':
            raise serializers.ValidationError('Choose an item or service.')

        if shop.type == 'salon':
            qs = Booking.objects.filter(shop=shop, date=date, time=time)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError('That slot is taken.')

        return data


class Public:
    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = BookingSerializer
    pagination_class = None

    def get_queryset(self):
        phone = self.request.query_params.get('phone', '').strip()
        if not phone:
            return Booking.objects.none()
        return Booking.objects.filter(phone=phone)


class BookingList(Public, generics.ListCreateAPIView):
    pass


class BookingCancel(Public, generics.DestroyAPIView):
    pass

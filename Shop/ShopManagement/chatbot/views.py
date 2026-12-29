import spacy
from django.utils import timezone
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from shop.models import Shop
from shop.serializers import ShopSerializer
from .flow import respond
from .models import Item

nlp = spacy.blank('en')


def tokenize(text):
    return [w.text for w in nlp(text)
            if w.is_alpha or w.like_num or ':' in w.text]


def item_data(items):
    return [{'id': i.id, 'name': i.name, 'price': i.price,
             'keyword': i.keyword, 'shop': ShopSerializer(i.shop).data}
            for i in items]


class Public(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]


class ChatView(Public):
    def post(self, request):
        message = str(request.data.get('message', '')).strip()
        if not message:
            return Response({'error': 'Message is empty'}, status=400)
        shops = ShopSerializer(Shop.objects.filter(is_active=True), many=True)
        items = Item.objects.select_related('shop').filter(shop__is_active=True)
        return Response(respond(
            message, shops.data, item_data(items),
            timezone.localtime().strftime('%H:%M:%S'), tokenize,
            request.data.get('shop_id')))


class ItemList(Public):
    def get(self, request):
        shop = str(request.query_params.get('shop', ''))
        items = Item.objects.filter(shop_id=shop) if shop.isdigit() else []
        return Response(item_data(items))
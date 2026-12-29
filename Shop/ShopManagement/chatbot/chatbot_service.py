from django.utils import timezone
from shop.models import Shop
from shop.serializers import ShopSerializer
from .nlp_processor import parse
from .normalizer import normalize as clean

def is_open(shop, now):
    start, end = shop.opening_time, shop.closing_time
    if start <= end:
        return start <= now <= end
    return now >= start or now <= end   # overnight shops


def answer(message, shops=()):
    return {'message': message, 'shops': ShopSerializer(shops, many=True).data}


def reply(message):
    text = clean(message)
    if text in ('hi', 'hello', 'hey', 'hai', 'vanakkam'):
        return answer('Hello! Ask me about shops, ratings, distance or timings.')
    if 'help' in text:
        return answer('Try: "food hubs within 10 km" or "best salon".')
    if 'thank' in text:
        return answer('You are welcome!')

    qs = Shop.objects.filter(is_active=True)
    for shop in qs:
        if shop.name.lower() in text:
            return answer(
                f'{shop.name}: open {shop.opening_time:%H:%M} to '
                f'{shop.closing_time:%H:%M}, {float(shop.distance):g} km away, '
                f'rated {shop.rating}.', [shop])

    q = parse(text)
    if not any(k in q for k in ('category', 'min_km', 'max_km', 'over_km',
                                'rating', 'time', 'open_now', 'sort')) \
            and not q['all']:
        return answer('Sorry, I did not understand. Type "help" for examples.')

    filters = {}
    if 'category' in q:
        filters['type'] = q['category']
    for key, lookup in (('min_km', 'distance__gte'), ('max_km', 'distance__lte'),
                        ('over_km', 'distance__gt')):
        if key in q:
            filters[lookup] = q[key]
    if 'rating' in q:
        op, value = q['rating']
        filters[f'rating__{op}'] = str(value)

    at = None
    if 'time' in q:
        verb, word, when = q['time']
        if word == 'at':
            at = when
        else:
            field = 'opening_time' if verb == 'open' else 'closing_time'
            if verb == 'open' and word != 'before':
                field = 'closing_time'
            op = {'before': 'lt', 'after': 'gt'}.get(word, 'gte')
            filters[f'{field}__{op}'] = when

    shops = list(qs.filter(**filters).order_by('distance'))
    if at:
        shops = [s for s in shops if is_open(s, at)]
    if 'open_now' in q:
        now = timezone.localtime().time()
        shops = [s for s in shops if is_open(s, now) == q['open_now']]

    if 'sort' in q:
        field = q['sort'].lstrip('-')
        shops.sort(key=lambda s: getattr(s, field),
                   reverse=q['sort'].startswith('-'))
        if q.get('first') and shops:
            best = getattr(shops[0], field)
            shops = [s for s in shops if getattr(s, field) == best]
    if 'limit' in q:
        shops = shops[:q['limit']]

    if not shops:
        return answer('No shops match your request.')
    if q['count']:
        return answer(f'There are {len(shops)} matching shops.', shops)
    return answer(f'I found {len(shops)} shop(s).', shops)
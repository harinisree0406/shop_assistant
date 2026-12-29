import re
from django.utils import timezone


def is_open(shop):
    now = timezone.localtime().strftime('%H:%M:%S')
    return shop['opening_time'] <= now <= shop['closing_time']


def about(shop):
    status = 'open now' if is_open(shop) else 'closed now'
    return f"{float(shop['distance']):g} km away, {status}"


def polish(text, result):
    message = result['message']
    items, shops = result.get('items'), result.get('shops')
    if items:
        cap = re.search(r'(?:under|below|less than)\s*(?:rs\.?|₹)?\s*(\d+)\b'
                        r'(?!\s*(?:km|kilomet))', text)
        if cap:
            items = [i for i in items if i['price'] <= int(cap[1])]
        cheap = re.search(r'cheap|budget|lowest price', text)
        if cheap:
            items = sorted(items, key=lambda i: i['price'])
        result['items'] = items
        if not items:
            result['message'] = 'Nothing in that budget. Try a higher amount.'
            return result
        top = items[0]
        label = 'Cheapest' if cheap else 'Nearest'
        result['message'] = (
            f"I found {len(items)} options. {label}: {top['name']} at "
            f"{top['shop']['name']} for ₹{top['price']}, {about(top['shop'])}.")
        result['suggestions'] = [f"cheapest {top['name'].lower()}", 'my orders']
    elif shops and message.startswith('I found'):
        top = shops[0]
        result['message'] = (
            f"I found {len(shops)} places. First is {top['name']}, "
            f"rated {top['rating']}, {about(top)}.")
        result['suggestions'] = ['open shops now', 'highest rated shop']
    elif message.startswith(('Sorry', 'Hello', 'No shops')):
        result['suggestions'] = ['I want biryani', 'book haircut',
                                 'reserve a table']
    return result
import re
from .engine import CATEGORIES, about, answer, normalize, out

PRICE = r'price|prices|cost|charge|charges|how much|service|services|menu|rate card'
BOOK = r'book|appointment|reserve|order'
INFO = r'rating|distance|how far|timing|timings|hours|open|closed|details'


def respond(message, shops, items, now, tokenize, shop_id=None):
    text = normalize(message, tokenize)
    has = lambda p: re.search(rf'\b(?:{p})\b', text)

    if has('cancel|my order|my orders|my booking|my bookings|order status'):
        return answer(message, shops, items, now, tokenize)

    target = next((s for s in shops
                   if has(normalize(s['name'], tokenize))), None)
    last = next((s for s in shops if s['id'] == shop_id), None)
    if not target and last and has(f'{PRICE}|{BOOK}|{INFO}'):
        types = [t for c in CATEGORIES if has(c) for t in CATEGORIES[c]]
        sold = {i['keyword'] for i in items if i['shop']['id'] == shop_id}
        asked = {i['keyword'] for i in items if has(i['keyword'])}
        new_search = has('shop|which|all|near|nearby|nearest|best|highest|'
                         'lowest|cheapest|within')
        other_table = has('table') and last['type'] != 'restaurant'
        if not new_search and not other_table and asked <= sold \
                and (not types or last['type'] in types):
            target = last

    if target:
        name = target['name']
        if has(PRICE):
            menu = [i for i in items if i['shop']['id'] == target['id']]
            menu = [i for i in menu if has(i['keyword'])] or menu
            lines = '\n'.join(f"{i['name']}: ₹{i['price']}" for i in menu)
            msg = f'Prices at {name}:\n{lines}' if menu else \
                f'No prices listed for {name}.'
            return out(msg, view='none', selected=target)
        info = f"{name}\nRating: {target['rating']}\n" \
               f"Distance: {about(target, now)}"
        if has(BOOK):
            what = {'salon': 'service', 'restaurant': 'time'}.get(
                target['type'], 'item')
            return out(f'Select the {what} for {name}.', [target],
                       view='detail', action='book', selected=target)
        return out(info, [target], view='detail', selected=target)

    result = answer(message, shops, items, now, tokenize)
    if len(result['shops']) == 1:
        s = result['shops'][0]
        return out(f"{s['name']}\nRating: {s['rating']}\n"
                   f"Distance: {about(s, now)}", [s],
                   view='detail', selected=s)
    if result['shops']:
        result.pop('action', None)
        result['view'] = 'names'
        result['message'] = f"{len(result['shops'])} shops found. Tap a name."
    return result
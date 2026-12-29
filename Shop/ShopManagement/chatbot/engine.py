import re
from difflib import get_close_matches

SYNONYMS = {
    'saloon': 'salon', 'salons': 'salon', 'saloons': 'salon', 'parlour': 'salon',
    'parlor': 'salon', 'barber': 'salon', 'cakes': 'cake', 'bakeries': 'bakery',
    'restaurants': 'restaurant', 'hotel': 'restaurant', 'hotels': 'restaurant',
    'groceries': 'grocery', 'supermarket': 'grocery', 'biriyani': 'biryani',
    'briyani': 'biryani', 'biriani': 'biryani', 'haircuts': 'haircut',
    'eggs': 'egg', 'puffs': 'puff', 'dosas': 'dosa', 'shops': 'shop'}
CATEGORIES = {
    'salon': ['salon'], 'restaurant': ['restaurant'], 'grocery': ['grocery'],
    'bakery': ['bakery'], 'cake': ['cake_hub'], 'food': ['food_hub', 'restaurant']}
VOCAB = list(CATEGORIES) + '''haircut facial shaving biryani dosa meals bread
puff milk rice sugar birthday shop rating nearest highest lowest cheapest
services price open closed within'''.split()
NUMBERS = dict(zip('one two three four five six seven eight nine ten'.split(),
                   map(str, range(1, 11))))
NUM = r'(\d+(?:\.\d+)?)'
KM = r'\s*(?:km|kms|kilomet\w*)'
HINTS = ['salon services', 'I want biryani', 'grocery price list']


def normalize(message, tokenize):
    text = message.lower().replace('hair cut', 'haircut')
    text = text.replace('p.m.', 'pm').replace('a.m.', 'am')
    words = []
    for w in tokenize(text):
        w = SYNONYMS.get(w, NUMBERS.get(w, w))
        if w.isalpha() and len(w) > 4 and w not in VOCAB:
            close = get_close_matches(w, VOCAB, 1, 0.85)
            w = close[0] if close else w
        words.append(w)
    return ' '.join(words)


def is_open(shop, at):
    start, end = shop['opening_time'], shop['closing_time']
    if start <= end:
        return start <= at <= end
    return at >= start or at <= end


def out(message, shops=(), items=(), **extra):
    return {'message': message, 'shops': list(shops), 'items': list(items),
            **extra}


def about(shop, now):
    state = 'open now' if is_open(shop, now) else 'closed now'
    return f"{float(shop['distance']):g} km away, {state}"


def answer(message, shops, items, now, tokenize):
    text = normalize(message, tokenize)
    has = lambda p: re.search(rf'\b(?:{p})\b', text)

    if has('hi|hello|hey|vanakkam') and len(text.split()) < 3:
        return out('Vanakkam! What do you need?', suggestions=HINTS)
    if has('thank|thanks'):
        return out('You are welcome!')
    if has('cancel|my order|my orders|my booking|my bookings|order status'):
        return out('Opening your orders.', action='my_bookings')

    named = next((s for s in shops
                  if has(normalize(s['name'], tokenize))), None)
    cats = [] if named else [c for c in CATEGORIES if has(c)]
    types = [t for c in cats for t in CATEGORIES[c]]
    products = [i for i in items if has(re.escape(i['keyword']) + 's?')]
    if has('cake') and not products and not has('shop|near|nearest|rating'):
        products = [i for i in items if 'cake' in i['keyword']]
    table = has('table|reserve|reservation')
    wants_menu = has('service|services|menu|price|prices|cost|how much|list|'
                     'items|order|buy|want|need')
    if has('food hubs?'):
        types = ['food_hub']
    if table:
        types = ['restaurant']
        products = []

    pool = [named] if named else shops
    if types and not named:
        pool = [s for s in pool if s['type'] in types]

    if not table and (products or wants_menu):
        found = products or (items if named or types else [])
        if named:
            found = [i for i in found if i['shop']['id'] == named['id']]
        elif types:
            found = [i for i in found if i['shop']['type'] in types]
        if found:
            cap = re.search(r'\b(?:under|below|less than) (?:rs )?(\d+)\b'
                            r'(?! ?(?:km|kilo))', text)
            if cap:
                found = [i for i in found if i['price'] <= int(cap[1])]
            cheap = has('cheap|cheapest|budget|lowest price')
            found = sorted(found, key=lambda i: (i['price'] if cheap else 0,
                                                 float(i['shop']['distance'])))
            if not found:
                return out('Nothing in that budget.', suggestions=HINTS)
            top = found[0]
            label = 'Cheapest' if cheap else 'Nearest'
            return out(f"{len(found)} options. {label}: {top['name']} at "
                       f"{top['shop']['name']}, ₹{top['price']}, "
                       f"{about(top['shop'], now)}.", items=found)
        if products or (wants_menu and (named or types)):
            return out('That is not listed at this shop.', suggestions=HINTS)

    understood = bool(named or types or table)
    span = re.search(NUM + f'(?:{KM})? (?:to|and) ' + NUM + KM, text) or \
        re.search(NUM + f'(?:{KM})? ' + NUM + KM, text)
    if span:
        low, high = sorted(map(float, span.groups()))
        pool = [s for s in pool if low <= float(s['distance']) <= high]
        understood = True
    else:
        m = re.search(r'(within|under|below|less than|beyond|above|over|more than) '
                      + NUM + KM, text)
        if m:
            far = m[1] in ('beyond', 'above', 'over', 'more than')
            pool = [s for s in pool
                    if (float(s['distance']) > float(m[2])) == far
                    or (not far and float(s['distance']) == float(m[2]))]
            understood = True
    if has('rating|rated|star|stars'):
        m = re.search(r'(above|over|more than|below|under|less than|at least) '
                      + NUM + r'(?![\d.])(?! ?(?:km|kilo))', text)
        if m:
            v = float(m[2])
            test = {'above': lambda r: r > v, 'over': lambda r: r > v,
                    'more than': lambda r: r > v, 'at least': lambda r: r >= v
                    }.get(m[1], lambda r: r < v)
            pool = [s for s in pool if test(float(s['rating']))]
            understood = True
    t = re.search(r'\b(open|opens|close|closes)\b.*?\b(before|after|till|until|at) '
                  r'(\d{1,2})(?::(\d\d))? ?(am|pm)?', text)
    if t:
        hour = int(t[3])
        if t[5]:
            hour = hour % 12 + (12 if t[5] == 'pm' else 0)
        at = f'{hour:02d}:{t[4] or "00"}:00'
        if t[2] == 'at':
            pool = [s for s in pool if is_open(s, at)]
        elif t[2] == 'before':
            key = 'opening_time' if t[1].startswith('open') else 'closing_time'
            pool = [s for s in pool if s[key] < at]
        else:
            pool = [s for s in pool if s['closing_time'] > at]
        understood = True
    elif has('closed|open'):
        want = not has('closed')
        pool = [s for s in pool if is_open(s, now) == want]
        understood = True

    pool = sorted(pool, key=lambda s: float(s['distance']))
    for pattern, key, high in (
            ('highest|best|top', 'rating', True),
            ('lowest|worst', 'rating', False),
            ('nearest|closest', 'distance', False),
            ('farthest|furthest', 'distance', True)):
        if has(pattern):
            understood = True
            pool.sort(key=lambda s: float(s[key]), reverse=high)
            n = re.search(r'\btop (\d+)', text)
            if n:
                pool = pool[:int(n[1])]
            elif pool:
                pool = [s for s in pool if s[key] == pool[0][key]]
            break
    if has('near me|nearby|all|shop'):
        understood = True

    if not understood:
        return out('Sorry, I did not understand. Try one of these.',
                   suggestions=HINTS)
    if not pool:
        return out('No shops match that.', suggestions=HINTS)
    if table:
        return out('Choose a restaurant and tap Book.', pool)
    first = pool[0]
    action = {'action': 'book'} if has('book|appointment') else {}
    lead = f'There are {len(pool)}.' if has('how many|count') else \
        f'I found {len(pool)}.'
    return out(f"{lead} {first['name']}: rated {first['rating']}, "
               f"{about(first, now)}, hours {first['opening_time'][:5]} to "
               f"{first['closing_time'][:5]}.", pool, **action)
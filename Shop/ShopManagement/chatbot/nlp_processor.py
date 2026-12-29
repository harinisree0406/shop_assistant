import re
from datetime import time

CATEGORIES = {
    'cake_hub': r'cake', 'food_hub': r'food',
    'salon': r'salon|saloon|parlou?r',
    'grocery': r'grocer|super ?market', 'restaurant': r'restaurant|hotel',
    'bakery': r'baker',
}
NUM = r'(\d+(?:\.\d+)?)'
KM = r'\s*(?:km|kilomet)\w*'


def clean(message):
    text = message.lower().replace('–', '-')
    return re.sub(r'[?!,]|\.(?!\d)', ' ', text).strip()


def parse(text):
    found = lambda pattern: re.search(pattern, text)
    q = {}
    for key, pattern in CATEGORIES.items():
        if found(pattern):
            q['category'] = key

    span = found(NUM + f'(?:{KM})?' + r'\s*(?:to|and|-)\s*' + NUM + KM)
    if span:
        q['min_km'], q['max_km'] = sorted(map(float, span.groups()))
    else:
        near = found(r'(?:within|under|below|less than|up ?to)\s*' + NUM + KM)
        far = found(r'(?:beyond|above|over|more than)\s*' + NUM + KM)
        if near:
            q['max_km'] = float(near[1])
        if far:
            q['over_km'] = float(far[1])

    if found(r'rating|rated|star'):
        m = found(r'(above|over|more than|greater than|below|under|less than|'
                  r'at least|minimum)\s*' + NUM + r'(?![\d.])(?!' + KM + ')')
        if m:
            op = {'at least': 'gte', 'minimum': 'gte', 'below': 'lt',
                  'under': 'lt', 'less than': 'lt'}.get(m[1], 'gt')
            q['rating'] = (op, float(m[2]))

    m = found(r'\b(open|close)s?\b.*?\b(before|after|till|until|at)\s+'
              r'(\d{1,2})(?::(\d\d))?\s*(am|pm)?')
    if m:
        hour, minute = int(m[3]), int(m[4] or 0)
        if m[5]:
            hour = hour % 12 + (12 if m[5] == 'pm' else 0)
        if hour < 24 and minute < 60:
            q['time'] = (m[1], m[2], time(hour, minute))
    elif found(r'\bclosed\b'):
        q['open_now'] = False
    elif found(r'\bopen\b'):
        q['open_now'] = True

    top = found(r'\btop (\d+)')
    if top:
        q['limit'] = int(top[1])
    if found(r'highest|best|\btop\b'):
        q['sort'], q['first'] = '-rating', not top
    elif found(r'lowest|worst'):
        q['sort'], q['first'] = 'rating', True
    elif found(r'nearest|closest'):
        q['sort'], q['first'] = 'distance', True
    elif found(r'farthest|furthest'):
        q['sort'], q['first'] = '-distance', True
    elif found(r'near ?by|near me'):
        q['sort'] = 'distance'
    elif found(r'(sort|order).*rating'):
        q['sort'] = '-rating'
    elif found(r'(sort|order).*distance'):
        q['sort'] = 'distance'

    q['count'] = bool(found(r'how many|count|number of'))
    q['all'] = bool(found(r'\ball\b'))
    return q
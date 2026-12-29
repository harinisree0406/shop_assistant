import re
from difflib import get_close_matches
import spacy
from shop.models import Shop
from .nlp_processor import clean

nlp = spacy.load('en_core_web_sm', disable=['parser', 'ner'])

WORDS = '''cake food salon grocery restaurant bakery shop shops within under
below above over beyond between rating rated star highest best lowest worst
nearest closest farthest open opens close closed before after near show
find all count help'''.split()

NUMBERS = {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5',
           'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10',
           'fifteen': '15', 'twenty': '20', 'thirty': '30', 'forty': '40',
           'fifty': '50'}

CATEGORY_WORDS = {'cake', 'food', 'salon', 'grocery', 'restaurant', 'bakery'}


def normalize(message):
    names = Shop.objects.values_list('name', flat=True)
    vocab = WORDS + [w for n in names for w in n.lower().split()]
    result = ''
    for token in nlp(clean(message)):
        word = token.text
        if word in NUMBERS:
            word = NUMBERS[word]
        elif token.lemma_ in CATEGORY_WORDS:
            word = token.lemma_
        elif word.isalpha() and len(word) > 3 and word not in vocab:
            match = get_close_matches(word, vocab, n=1, cutoff=0.8)
            word = match[0] if match else word
        result += word + token.whitespace_
    return re.sub(r'(\d) point (\d)', r'\1.\2', result)
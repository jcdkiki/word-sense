from ruwordnet import RuWordNet
from pymorphy3 import MorphAnalyzer
import sys

wn = RuWordNet()
morph = MorphAnalyzer(lang="ru")

stop_words = None
with open("stop_words.txt") as f:
    stop_words = [x.strip() for x in f.readlines()]
    stop_words = set([x for x in stop_words if len(x) != 0])

LETTERS = " абвгдеёжзийклмнопрстуфхцчшщъыьэюя"

def prepare_line(line):
    res = line.lower()
    res = ''.join([c for c in res if c in LETTERS])
    return res.replace('ё', 'е')

def get_lemmas(text):
    tmp = prepare_line(text)
    return [morph.parse(w)[0].normal_form for w in tmp.split() if len(w) > 2]

def get_context(synset):
    context = []
    context.extend(get_lemmas(synset.title))
    context.extend(get_lemmas(synset.definition))
    return context

for line in sys.stdin:
    print(line.strip())
    if not line.strip():
        continue

    line = prepare_line(line)
    words = [morph.parse(w)[0].normal_form for w in line.split() if len(w) > 2]

    word_idx = int(input())

    target_word = words[word_idx]

    best_sense = None
    max_score = -1

    senses = wn.get_senses(target_word)
    
    if not senses:
        print(f"word sense not found")
        continue

    for sense in senses:
        context = []

        context.extend(get_context(sense.synset))
        
        for phrase in sense.phrases:
            context.extend(get_lemmas(phrase.name))

        for hyper in sense.synset.hypernyms:
            context.extend(get_context(hyper))
            for hyper2 in hyper.hypernyms:
                context.extend(get_context(hyper2))

        for hypo in sense.synset.hyponyms:
            context.extend(get_lemmas(hypo.title))

        for rel in sense.synset.related:
            context.extend(get_lemmas(rel.title))

        context_set = set(context) - stop_words
        
        print(sense.synset.title)
        print("context:", *context_set)

        score = 0
        for i, lemma in enumerate(words):
            if i == word_idx:
                continue
            if lemma in context_set:
                score += 1
        
        if score > max_score:
            max_score = score
            best_sense = sense

    if best_sense:
        print(f"MAX SCORE: {max_score}")
        print(f"SENSE: {best_sense.synset.title}")
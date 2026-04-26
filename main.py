from ruwordnet import RuWordNet
from pymorphy3 import MorphAnalyzer
import sys
from navec import Navec
import numpy as np

wn = RuWordNet()
navec = Navec.load('navec_news_v1_1B_250K_300d_100q.tar')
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

def process_synset(synset, context, i = 0):
    if i == 3:
        return

    for hyper in synset.hypernyms:
        context.extend(get_context(hyper))
        process_synset(hyper, context, i + 1)

def cosine_sim(a, b):
    return np.dot(a, b)/(np.linalg.norm(a)*np.linalg.norm(b))

for line in sys.stdin:
    print(line.strip())
    if not line.strip():
        continue

    line = prepare_line(line)
    line = line.split()
    words = [morph.parse(w)[0].normal_form for w in line]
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

        process_synset(sense.synset, context)
        
        for hypo in sense.synset.hyponyms:
            context.extend(get_context(hypo))

        for rel in sense.synset.related:
            context.extend(get_context(rel))

        context_set = set(context) - stop_words

        print(f"  {sense.synset.title}:", *context_set)

        context_embeddings = []
        for w in context_set:
            try:
                context_embeddings.append(navec[w])
            except Exception as e:
                pass

        score = 0
        cnt = 0
        for i, lemma in enumerate(words):
            if i == word_idx:
                continue

            try:
                emb = navec[lemma]
                for ctx in context_embeddings:
                    score += cosine_sim(emb, ctx)
                    cnt += 1
            except:
                pass

        score /= cnt
        print(f"  score: {score}")
        if score > max_score:
            max_score = score
            best_sense = sense

    if best_sense:
        print()
        print(f"score: {max_score}")
        print(f"sense: {best_sense.synset.title}")
        print(f"definition: {best_sense.synset.definition}")
        print(f"synonyms:", ', '.join([x.title.lower() for x in best_sense.synset.pos_synonyms]))
        print(f"hypernyms:", ', '.join([x.title.lower() for x in best_sense.synset.hypernyms]))
        print(f"hyponyms:", ', '.join([x.title.lower() for x in best_sense.synset.hyponyms]))
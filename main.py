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

def split(l):
    s = ' '.join(l)
    s = s.lower()
    s = prepare_line(s)
    result = [morph.parse(w)[0].normal_form for w in s.split()]
    return [x for x in result if len(x) > 2]

for line in sys.stdin:
    print(line.strip())
    line = prepare_line(line)

    if not line.strip():
        continue

    words = line.split()
    word_idx = int(input())
    words = [ morph.parse(w)[0].normal_form for w in words ]
    
    best_sense = None
    best_score = -1

    senses = wn.get_senses(words[word_idx])
    for sense in senses:
        total = []
        total += split([x.title.lower() for x in sense.synset.hyponyms])
        total += split([x.title.lower() for x in sense.synset.hypernyms])
        total += split([x.title.lower() for x in sense.synset.pos_synonyms])
        total += split([x.title.lower() for x in sense.synset.related])
        total += split([x.title.lower() for x in sense.synset.meronyms])
        total += split([x.name for x in sense.phrases])
        
        hypernyms_2 = []
        for hyp in sense.synset.hypernyms:
            hypernyms_2 += hyp.hypernyms
        total += split([x.title.lower() for x in hypernyms_2])
        print(hypernyms_2)

        definition = prepare_line(sense.synset.definition)
        total += [morph.parse(w)[0].normal_form for w in definition.split() if len(w) > 2]
        total = set(total) - stop_words

        print(sense.synset.title)
        print("контекст:", total)
        
        matched = []
        for i, word in enumerate(words):
            if i == word_idx:
                continue

            if word in total:
                matched.append(word)
        #print("matched:", matched)

        if len(matched) > best_score:
            best_score = len(matched)
            best_sense = sense
    
    if best_sense is None:
        print("BEST SENSE: NONE")
    else:
        print(f"BEST SENSE (SCORE {best_score}): {best_sense.synset.title}")
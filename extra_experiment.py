"""Extra experiment: compare a 4-gram model with the baseline trigram.
Uses the same corpus, k=0.01, 200 samples and temperature=1.0.
"""
import csv, random
from pathlib import Path
from tinygen.ngram import NGramModel, clean_corpus, generate
from tinygen.metrics import distinct_n, copy_rate
from tinygen.fact_check import load_facts, check_announcement
ROOT = Path(__file__).resolve().parent
raw = (ROOT/'data'/'announcements_train.txt').read_text(encoding='utf-8').splitlines()
train = clean_corpus(raw)
model = NGramModel(n=4, k=0.01).fit(train)
rng = random.Random(2028)
lines = [generate(model, rng, strategy='sample', temperature=1.0) for _ in range(200)]
out = ROOT/'results'/'extra'
out.mkdir(parents=True, exist_ok=True)
(out/'samples_n4.txt').write_text('\n'.join(lines)+'\n', encoding='utf-8')
facts = load_facts(ROOT/'data'/'timetable_facts.csv')
verdicts = [check_announcement(x, facts) for x in lines]
v, imp, nc = (verdicts.count(x) for x in ('valid','impossible','no_claim'))
hall = imp/(v+imp) if v+imp else 0.0
with (out/'metrics_n4.csv').open('w', newline='', encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['setting','samples','distinct_2','copy_rate','valid','impossible','no_claim','hallucination_rate'])
    w.writerow(['4gram_t1.0',200,round(distinct_n(lines,2),4),round(copy_rate(lines,set(train)),4),v,imp,nc,round(hall,4)])
print(f'n=4 k=0.01: distinct-2={distinct_n(lines,2):.4f}, copy={copy_rate(lines,set(train)):.4f}, valid={v}, impossible={imp}, no_claim={nc}, hallucination={hall:.4f}')

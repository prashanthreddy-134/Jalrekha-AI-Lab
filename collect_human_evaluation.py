"""Validate real human ratings and calculate inter-rater agreement.
Run only after two people have independently completed the rating sheets.
"""
import csv, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent; R=ROOT/'results'
def read(name):
    with (R/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def validate(rows, who):
    for i,r in enumerate(rows,2):
        if r.get('rater','').strip()!=who: raise ValueError(f'{who}: row {i} must have rater={who}')
        try: score=int(r['reads_well'])
        except: raise ValueError(f'{who}: row {i} reads_well must be an integer 1-5')
        if score not in range(1,6): raise ValueError(f'{who}: row {i} reads_well must be 1-5')
        if r.get('invents','').strip().lower() not in ('yes','no'): raise ValueError(f'{who}: row {i} invents must be yes/no')
    return rows
r1=validate(read('human_ratings_blinded.csv'),'Rater 1'); r2=validate(read('human_ratings_rater2.csv'),'Rater 2')
if len(r1)!=120 or len(r2)!=40: raise ValueError(f'Expected 120 Rater 1 rows and 40 Rater 2 rows; got {len(r1)} and {len(r2)}')
key={r['line_id']:r['setting'] for r in read('human_rating_key.csv')}
if len(key)!=120: raise ValueError('Rating key must contain 120 unique line IDs')
by1={r['line_id']:r for r in r1}; by2={r['line_id']:r for r in r2}
if len(by1)!=120 or len(by2)!=40 or not set(by2).issubset(by1): raise ValueError('Line IDs are duplicated or Rater 2 contains lines outside the 120-line sample')
combined=[]
for who,rows in [('Rater 1',r1),('Rater 2',r2)]:
    for r in rows: combined.append({'line':r['line'],'setting':key[r['line_id']],'rater':who,'reads_well':r['reads_well'],'invents':r['invents'].lower()})
with (R/'human_ratings.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['line','setting','rater','reads_well','invents']);w.writeheader();w.writerows(combined)
match_read=sum(int(by1[i]['reads_well'])==int(by2[i]['reads_well']) for i in by2)
match_invents=sum(by1[i]['invents'].strip().lower()==by2[i]['invents'].strip().lower() for i in by2)
result={'overlap_lines':len(by2),'exact_readability_agreement':round(match_read/len(by2),4),'exact_invents_agreement':round(match_invents/len(by2),4),'readability_matches':match_read,'invents_matches':match_invents,'ratings_total':len(combined),'note':'Exact agreement; no chance-corrected statistic is calculated.'}
(R/'human_agreement.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))

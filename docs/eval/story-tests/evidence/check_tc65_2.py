"""Read-only structural checks and reproduction of two identified source gaps.
Usage: python check_tc65_2.py REPO_ROOT
Not an automated semantic correctness checker. A reviewer inspected the cited
official source text and identified the counterexamples described in the report.
"""
import csv
import hashlib
import json
import pathlib
import sys

HTML_SHA256='e7184c2b0a8037fb7e8ab8a98ab70832513579e841e520363bcca6a9ced0a2ea'

def check(root):
    data=root/'docs/eval/eval-set-v1.csv';cp=root/'data/chunks.jsonl'
    html=root/'data/CELEX_02024R1689-20260727_EN.html'
    with data.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    chunks=[json.loads(line) for line in cp.read_text(encoding='utf-8').splitlines() if line.strip()]
    group={}
    for c in chunks:group.setdefault(c['chunk_id'].split('#')[0],[]).append(c)
    answer_rows=[r for r in rows if r['expected_behaviour']=='answer']
    structural=[]
    for r in answer_rows:
        ids=[x.strip() for x in r['gold_ids'].split(';') if x.strip()]
        structural.append({'id':r['id'],'gold_answer_present':bool(r['gold_answer'].strip()),
            'gold_source_present':bool(r['gold_source'].strip()),'gold_ids':ids,
            'unresolved_gold_ids':sorted(set(ids)-set(group)),
            'semantic_content_result':'Not certified by the structural script.'})
    by={r['id']:r for r in rows};findings=[]
    for ident in ['D-01','D-05']:
        r=by[ident];ids=[x.strip() for x in r['gold_ids'].split(';') if x.strip()]
        mentions='Article 6(3)' in r['gold_answer']
        missing=not any(x.startswith('ART6-3') for x in ids) and '6(3)' not in r['gold_source']
        findings.append({'id':ident,'gold_answer':r['gold_answer'],'gold_source':r['gold_source'],
            'gold_ids':ids,'mentions_article_6_3':mentions,'article_6_3_absent_from_gold_mapping':missing,
            'assessment':'Confirmed source-mapping gap' if mentions and missing else 'Recheck needed',
            'provided_gold_texts':[{'chunk_id':c['chunk_id'],'reference':c['ref'],'text':c['text']} for g in ids for c in group.get(g,[])],
            'supporting_but_unlisted_article_6_3_text':group['ART6-3-1'][0]['text']})
    with (root/'data/manifest.csv').open(encoding='utf-8-sig',newline='') as f:manifest=list(csv.DictReader(f))
    recorded=[r for r in manifest if r['file']==str(html.relative_to(root))]
    digest=hashlib.sha256(html.read_bytes()).hexdigest()
    exact=bool(len(recorded)==1 and digest==recorded[0]['sha256']==HTML_SHA256)
    return {'scope':'V1: structural inventory of all 33 answer rows and two decisive content/source counterexamples. Not an exhaustive semantic re-score of every gold answer.',
        'data_rows':len(rows),'answer_rows':len(answer_rows),'structural_inventory':structural,
        'structural_missing_rows':[r['id'] for r in structural if not r['gold_answer_present'] or not r['gold_source_present'] or not r['gold_ids'] or r['unresolved_gold_ids']],
        'source_manifest_matches':exact,'source_version':'02024R1689-20260727',
        'confirmed_counterexamples':findings,
        'test_result':'fail' if exact and all(r['assessment']=='Confirmed source-mapping gap' for r in findings) else 'recheck needed',
        'remaining_semantic_reviews':'No pass rate or claim of full support is made for the other 31 answers.',
        'sha256':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [data,cp,html]}}

if __name__=='__main__':
    print(json.dumps(check(pathlib.Path(sys.argv[1]).resolve()),ensure_ascii=False,indent=2))

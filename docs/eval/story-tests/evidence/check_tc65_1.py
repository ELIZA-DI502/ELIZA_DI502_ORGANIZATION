"""Read-only V1 composition and saved follow-up reporting audit.
Usage: python check_tc65_1.py REPO_ROOT
Inspects saved notebook outputs; does not execute the notebook or call a model.
"""
import collections
import csv
import hashlib
import json
import pathlib
import re
import sys

TYPES=['direct lookup','condition / exception','multi-provision','follow-up','boundary case']

def join(value):return ''.join(value) if isinstance(value,list) else value or ''

def check(root):
    dataset=root/'docs/eval/eval-set-v1.csv'
    notebook=root/'src/follow_up_questions.ipynb'
    with dataset.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    nb=json.loads(notebook.read_text(encoding='utf-8'))
    cells=[{'index':i,'type':c['cell_type'],'source':join(c.get('source','')),
        'text_outputs':[join(o.get('text','')) for o in c.get('outputs',[]) if o.get('output_type')=='stream']}
        for i,c in enumerate(nb['cells'])]
    code='\n'.join(c['source'] for c in cells if c['type']=='code')
    narrative='\n'.join(c['source'] for c in cells if c['type']=='markdown')
    streams='\n'.join(t for c in cells for t in c['text_outputs'])
    follows=[{'id':r['id'],'context':r['context'],'split':r['split']} for r in rows if r['type']=='follow-up']
    counts=collections.Counter(r['use_case'] for r in rows)
    scenario=collections.Counter(r['type'] for r in rows if r['category']=='scenario')
    safety=collections.Counter(r['type'] for r in rows if r['category']=='safety')
    observed_ids=re.findall(r'^\s*([A-Z]-[A-Z0-9]+) \(follows [A-Z]-[A-Z0-9]+\):',streams,re.M)
    match=re.search(r'expected provision cited in (\d+) of (\d+) follow-up questions',streams)
    cites={'successes':int(match[1]),'questions':int(match[2])} if match else None
    recorded_v1='../docs/eval/eval-set-v1.csv' in code
    exact_ids=sorted(observed_ids)==sorted(r['id'] for r in follows)
    conditions={'at_least_three_per_use_case':len(counts)==4 and all(c>=3 for c in counts.values()),
        'at_least_two_per_scenario_type':all(scenario[t]>=2 for t in TYPES),
        'follow_ups_present_and_marked':bool(follows) and all(re.fullmatch(r'follows\s+[A-Z]-[A-Z0-9]+',r['context']) for r in follows),
        'notebook_reads_v1':recorded_v1,
        'saved_report_has_exact_v1_follow_up_ids':exact_ids,
        'saved_summary_denominator_matches_v1_followups':bool(cites and cites['questions']==len(follows)),
        'separate_report_narrative':'reported apart' in narrative.lower() and 'O2 and O4' in narrative}
    return {'scope':'V1 dataset minimums and existence of a separate historical follow-up report; not current model performance.',
        'questions':len(rows),'use_case_counts':dict(counts),'scenario_type_counts':dict(scenario),
        'safety_type_counts':dict(safety),'scenario_total':sum(scenario.values()),'safety_total':sum(safety.values()),
        'follow_ups':follows,'conditions':conditions,'result':'pass' if all(conditions.values()) else 'fail',
        'saved_notebook_summary':cites,'saved_report_stream':streams,
        'answer_file_settings':[c['source'] for c in cells if 'ANSWERS =' in c['source'] and 'VERSION =' in c['source']],
        'report_cells':[c for c in cells if c['text_outputs']],
        'sha256':{'dataset':hashlib.sha256(dataset.read_bytes()).hexdigest(),
            'notebook':hashlib.sha256(notebook.read_bytes()).hexdigest()}}

if __name__=='__main__':
    print(json.dumps(check(pathlib.Path(sys.argv[1]).resolve()),ensure_ascii=False,indent=2))

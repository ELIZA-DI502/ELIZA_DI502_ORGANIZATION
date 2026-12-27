"""Read-only split integrity audit; no model calls or repository writes.
Usage: python check_tc65_6.py REPO_ROOT SNAPSHOT09_CSV SNAPSHOT11_CSV REVIEWED_V1_CSV
Historical reference CSVs must be obtained at commits specified in the evidence.
This script does not infer held-out cleanliness or approve a changed freeze date.
"""
import collections
import csv
import hashlib
import json
import pathlib
import re
import sys

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def check(root,snapshot09,snapshot11,reviewed):
    result={'checks':[]}
    for version in ['v1','v2']:
        p=root/f'docs/eval/eval-set-{version}.csv';rows=read(p)
        counts=collections.Counter(r['split'] for r in rows)
        ids=collections.Counter(r['id'] for r in rows);by_id={r['id']:r for r in rows}
        duplicates=sorted(i for i,c in ids.items() if c>1)
        invalid_split=[r['id'] for r in rows if r['split'] not in ['test','val']]
        empty_ids=[i for i,r in enumerate(rows,2) if not r['id'].strip()]
        pairs=[];problems=[]
        for r in rows:
            context=r['context'].strip()
            if r['type']=='follow-up' or context:
                m=re.fullmatch(r'follows\s+([A-Z]-[A-Z0-9]+)',context)
                parent=by_id.get(m[1]) if m else None
                ok=bool(parent and r['type']=='follow-up' and parent['split']==r['split'])
                pairs.append({'id':r['id'],'parent_id':m[1] if m else None,
                    'split':r['split'],'parent_split':parent['split'] if parent else None,'same_split':ok})
                if not ok:problems.append(r['id'])
        enough=bool(rows) and 3*counts['test']>=len(rows)
        passed=enough and not duplicates and not empty_ids and not invalid_split and not problems
        result['checks'].append({'version':version,'questions':len(rows),'split_counts':dict(counts),
            'test_fraction':counts['test']/len(rows) if rows else None,
            'at_least_one_third_test':enough,'duplicate_ids':duplicates,'empty_id_rows':empty_ids,
            'invalid_split_rows':invalid_split,'follow_up_pairs':pairs,'follow_up_problems':problems,
            'structural_result':'pass' if passed else 'fail','dataset_sha256':digest(p)})
    a=read(snapshot09);b=read(snapshot11);current_snapshot=root/'docs/eval/eval-set-v1-test.csv'
    current=read(current_snapshot);v1=read(root/'docs/eval/eval-set-v1.csv')
    original={r['id']:r for r in read(reviewed)};now={r['id']:r for r in v1}
    test_ids=lambda rr: sorted(r['id'] for r in rr)
    result['freeze_evidence']={
        'snapshot09_commit':'842c6925e59968b69cec5ed92a582157356f7c22',
        'snapshot11_commit':'11a098a8c43b7ea8ade1933f98727a90eaee07a5',
        'reviewed_content_commit':'c62de1c0cd7849fa05f1c74f8614ab37bb91796c',
        'expected_snapshot_sha256':'f68bfa569b69783ba2d0203c7ecbc2a0317c9bbf24225100f406e8f16aac9d0a',
        'snapshot09_sha256':digest(snapshot09),'snapshot11_sha256':digest(snapshot11),
        'frozen_repo_snapshot_sha256':digest(current_snapshot),
        'snapshot_bytes_identical':snapshot09.read_bytes()==snapshot11.read_bytes()==current_snapshot.read_bytes(),
        'test_membership_matches_authoritative_v1':test_ids(a)==test_ids(b)==test_ids(current)==test_ids([r for r in v1 if r['split']=='test']),
        'reviewed_v1_records_unchanged':original==now,
        'documentary_decision':'Story page records passed under Q-32: split fixed 09/11; reviewed content frozen 14/11. Not a claim that reviewed content was frozen on 11/11.'}
    return result

if __name__=='__main__':
    print(json.dumps(check(*(pathlib.Path(s).resolve() for s in sys.argv[1:5])),ensure_ascii=False,indent=2))

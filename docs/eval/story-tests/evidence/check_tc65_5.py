"""Read-only documentary review audit; not a new legal/gold-answer review.
Usage: python check_tc65_5.py REPO_ROOT REVIEWED_V1_CSV
Reviewer identities below are from data-card decision Q-29 and the v2 change log,
not guessed from an empty reviewer-name column. Flag closure needs the cited
Jira/data-card/check-document evidence; this script does not infer closure.
"""
import collections
import csv
import hashlib
import json
import pathlib
import sys

def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def reviewer_for(row):
    if row['id']=='B-08':return 'Gözde Nur'
    return {'A':'Yaren','B':'Yeşim','C':'Gözde Nur','D':'Kaan'}[row['id'].split('-')[0]]

def audit(root,reviewed_v1):
    original={r['id']:r for r in read(reviewed_v1)}
    frozen={r['id']:r for r in read(root/'docs/eval/eval-set-v1.csv')}
    changed=[i for i in frozen if original.get(i)!=frozen[i]]
    output={'scope':'Recorded independent review and documented flag closure, not gold correctness.',
        'v1_comparison':{'reviewed_commit':'c62de1c','frozen_commit':'2a39298',
            'reviewed_rows':len(original),'frozen_rows':len(frozen),
            'changed_rows':changed,'removed_ids':sorted(set(original)-set(frozen)),
            'identical_csv_records':original==frozen},'checks':[]}
    for v in ['v1','v2']:
        p=root/f'docs/eval/eval-set-{v}.csv';rows=read(p)
        details=[];missing=[];selfreview=[];counts=collections.Counter()
        for r in rows:
            reviewer=reviewer_for(r);counts[reviewer]+=1
            if not r['reviewer'].strip():missing.append(r['id'])
            if r['author'].strip().casefold()==reviewer.casefold():selfreview.append(r['id'])
            details.append({'id':r['id'],'author':r['author'],
                'documented_reviewer':reviewer,'reviewer_identity_source':
                'Q-29 + KAN-52 closure' if r['id'] in original else 'data-card v2 change-log author/reviewer column',
                'review_note':r['reviewer']})
        output['checks'].append({'version':v,'questions':len(rows),
            'missing_review_notes':missing,'self_review_rows':selfreview,
            'documented_reviewer_counts':dict(counts),
            'mechanical_identity_check':'pass' if not missing and not selfreview else 'fail',
            'dataset_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
            'flag_closure':'See human/documentary evidence; not inferred by regex.',
            'rows':details})
    return output

if __name__=='__main__':
    print(json.dumps(audit(pathlib.Path(sys.argv[1]).resolve(),pathlib.Path(sys.argv[2]).resolve()),ensure_ascii=False,indent=2))

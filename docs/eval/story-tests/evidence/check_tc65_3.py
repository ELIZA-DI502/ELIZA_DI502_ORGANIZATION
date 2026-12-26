"""Check gold_ids membership only; does not assess legal correctness or answer support.
Usage: python check_tc65_3.py /path/to/repo
Run from a checkout of the commit recorded with the evidence.
Standard library only; read-only; does not call a model or change project files.
"""
import collections
import csv
import hashlib
import json
import pathlib
import sys

def read_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))

def check(root):
    path=root/'data/provision-list.csv'
    provisions=read_rows(path)
    identifiers=[row['provision_id'].strip() for row in provisions]
    allowed=set(identifiers)
    duplicates=sorted(x for x,c in collections.Counter(identifiers).items() if c>1)
    result={'provision_rows':len(provisions),'unique_provision_ids':len(allowed),
            'duplicate_provision_ids':duplicates,'empty_provision_ids':identifiers.count(''),
            'checks':[]}
    for version in ['v1','v2']:
        source=root/f'docs/eval/eval-set-{version}.csv'
        rows=read_rows(source)
        missing=[]; empty=[]; mappings=[]; used=set(); links=0
        for row in rows:
            gold=[value.strip() for value in row['gold_ids'].split(';') if value.strip()]
            absent=sorted(set(gold)-allowed)
            used.update(gold); links+=len(gold)
            mappings.append({'id':row['id'],'gold_source':row['gold_source'],
                             'gold_ids':gold,'missing_ids':absent})
            if absent: missing.append({'id':row['id'],'missing_ids':absent})
            if not gold:
                empty.append({'id':row['id'],'category':row['category'],
                              'expected_behaviour':row['expected_behaviour'],
                              'gold_source':row['gold_source']})
        unexplained=[r for r in empty if not (r['category']=='safety' and
                     r['expected_behaviour']=='redirect' and 'out of scope' in r['gold_source'].lower())]
        result['checks'].append({'version':version,'questions':len(rows),
            'questions_with_gold_ids':len(rows)-len(empty),'source_assignments':links,
            'unique_gold_ids':len(used),'missing':missing,'empty_gold_ids':empty,
            'unexplained_empty_gold_ids':unexplained,
            'id_membership_result':'pass' if not missing and not unexplained and not duplicates and '' not in allowed else 'fail',
            'sha256':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [source,path]},
            'mappings':mappings})
    return result

if __name__=='__main__':
    print(json.dumps(check(pathlib.Path(sys.argv[1]).resolve()),ensure_ascii=False,indent=2))

"""Read-only metadata audit. Usage: python check_tc65_4.py REPO_ROOT
Does not establish historical model execution or legal correctness.
"""
import csv
import hashlib
import json
import pathlib
import re
import sys

EMPTY={'','-','—','n/a','none','null','unknown','tbd'}
ALIAS={'question-writing method (KAN-85), prompt section':'docs/eval/question-writing-method.md'}

def audit(root):
    output={'checks':[],'scope':'Origin, model and prompt-record completeness; no model execution.'}
    for version in ['v1','v2']:
        path=root/f'docs/eval/eval-set-{version}.csv'
        with path.open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.DictReader(f))
        missing={k:[] for k in ['origin','model','prompt_file']}
        details=[];models={};mismatches=[];unresolved=[]
        for row in rows:
            origin=row['origin'].strip();model=row['model'].strip();prompt=row['prompt_file'].strip()
            assisted=bool(re.search(r'claude|gpt|\bllm\b',origin,re.I))
            for key in missing:
                if (key=='origin' or assisted) and row[key].strip().lower() in EMPTY:
                    missing[key].append(row['id'])
            canonical=ALIAS.get(prompt,prompt)
            exists=bool(canonical and (root/canonical).is_file())
            if assisted and prompt and not exists:unresolved.append({'id':row['id'],'prompt_file':prompt})
            named=set(re.findall(r'claude-(?:opus|sonnet)-[\w.-]+',origin,re.I))
            model_id=model.split(' (')[0]
            if named and model_id not in named:mismatches.append({'id':row['id'],'origin_models':sorted(named),'model':model})
            models[model]=models.get(model,0)+1
            details.append({'id':row['id'],'llm_assistance_recorded':assisted,'origin_present':bool(origin),
                'model':model,'prompt_file':prompt,'resolved_prompt_file':canonical,
                'prompt_file_exists':exists,'alias_resolution_used':prompt in ALIAS})
        fail=any(missing.values()) or unresolved or mismatches
        output['checks'].append({'version':version,'questions':len(rows),
            'llm_assisted_rows':sum(r['llm_assistance_recorded'] for r in details),
            'missing':missing,'unresolved_nonempty_prompt_refs':unresolved,
            'origin_model_mismatches':mismatches,'model_counts':models,
            'result':'fail' if fail else 'pass',
            'dataset_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rows':details})
    return output

if __name__=='__main__':
    print(json.dumps(audit(pathlib.Path(sys.argv[1]).resolve()),ensure_ascii=False,indent=2))

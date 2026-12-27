"""Read-only template-completeness audit.
Usage: python check_tc65_7.py ORIGINAL_TEMPLATE_MD CURRENT_DATA_CARD_MD
Question identity and completeness are mechanical checks; relevance of answers
and the justification for N/A were reviewed separately in the evidence note.
"""
import collections
import hashlib
import json
import pathlib
import re
import sys

SECTIONS=['Motivation','Composition','Collection Process',
    'Preprocessing/ Cleaning/ Labeling','Uses','Distribution','Maintenance']
META=['Date Updated:','Last Updated by:','Team Name:','Team Members:','Dataset Name:']

def extract(path):
    section=None;rows=[];metadata={}
    for line_no,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
        if line.startswith('## '):section=line[3:].strip()
        if not line.startswith('|'):continue
        cells=[c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells)==2 and cells[0] in META:metadata[cells[0]]=cells[1]
        if section not in SECTIONS:continue
        if len(cells)==3 and cells[0].isdigit():question,answer=cells[1:]
        elif len(cells)==2 and cells[0] not in ['Question','---'] and not re.fullmatch('[-: ]+',cells[0]):question,answer=cells
        else:continue
        rows.append({'section':section,'line':line_no,'question':question,'answer':answer})
    return rows,metadata

def check(template,current):
    source,_=extract(template);actual,meta=extract(current)
    key=lambda row:(row['section'],row['question'])
    expected={key(r) for r in source};observed={key(r) for r in actual}
    missing=sorted(expected-observed);extra=sorted(observed-expected)
    duplicates=[list(k) for k,c in collections.Counter(key(r) for r in actual).items() if c>1]
    empty=[];notes=[];na=[]
    for r in actual:
        optional=r['question']=='Any other comments?'
        if optional:notes.append({'section':r['section'],'line':r['line'],'answer':r['answer']})
        elif r['answer'].strip().lower() in ['', '-', '—', 'tbd', 'todo', 'to be filled', 'pending']:
            empty.append(r)
        if r['answer'].lower().startswith('not applicable'):na.append(r)
    missing_meta=[name for name in META if not meta.get(name,'').strip()]
    count_by_section={section:{'template':sum(r['section']==section for r in source),
        'data_card':sum(r['section']==section for r in actual)} for section in SECTIONS}
    result='pass' if not missing and not empty and not duplicates and not missing_meta else 'fail'
    return {'scope':'Template coverage/completion, not certification of every factual/legal claim.',
        'template_questions':len(source),'current_questions':len(actual),
        'substantive_questions':len(actual)-len(notes),'optional_comments':notes,
        'section_counts':count_by_section,'missing_questions':missing,'extra_questions':extra,
        'duplicate_questions':duplicates,'empty_substantive_answers':empty,
        'not_applicable_answers':na,'metadata':meta,'missing_metadata':missing_meta,
        'mechanical_result':result,'rows':actual,
        'sha256':{'template':hashlib.sha256(template.read_bytes()).hexdigest(),
            'data_card':hashlib.sha256(current.read_bytes()).hexdigest()}}

if __name__=='__main__':
    print(json.dumps(check(*(pathlib.Path(s).resolve() for s in sys.argv[1:3])),ensure_ascii=False,indent=2))

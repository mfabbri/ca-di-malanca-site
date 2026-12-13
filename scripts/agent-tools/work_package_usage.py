"""Aggregate distinct, explicitly supplied full Codex thread logs. No raw export."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import uuid
import usage


def inspect(path):
    ids=set(); started=completed=0; active=False; digest=hashlib.sha256()
    with Path(path).open('rb') as f:
        for raw in f:
            digest.update(raw)
            if not raw.strip(): continue
            e=json.loads(raw.decode('utf-8-sig'))
            if not isinstance(e,dict): raise ValueError('invalid event')
            p=e.get('payload')
            if not isinstance(p,dict): continue
            if e.get('type')=='session_meta':
                ids.add(str(uuid.UUID(str(p.get('id')))))
            if p.get('type')=='task_started':
                if active: raise ValueError('overlapping turn markers')
                started+=1; active=True
            elif p.get('type')=='task_complete':
                if not active: raise ValueError('unmatched completion')
                completed+=1; active=False
    if len(ids)!=1 or not started or started!=completed or active:
        raise ValueError('missing/ambiguous session ID or incomplete turns')
    return next(iter(ids)),digest.hexdigest(),started


def aggregate(parent,workers):
    ids=set(); hashes=set(); reports=[]
    for i,path in enumerate([parent,*workers]):
        # Fail closed on modified logs while scanning; no identifiers or file paths in output.
        try:
            identity,before,turns=inspect(path)
            if identity in ids or before in hashes: raise ValueError('duplicate session')
            r=usage.summarize(path)
            if inspect(path)!=(identity,before,turns): raise ValueError('log changed')
            if r['quality'] not in ('reconciled','single_source') or r['issues']:
                raise ValueError('metrics require review')
            if r['turn_count']!=turns or r['task_started_events']!=turns:
                raise ValueError('turn count mismatch')
            ids.add(identity); hashes.add(before)
        except (OSError,ValueError,TypeError,KeyError,UnicodeError,RecursionError):
            raise ValueError(f'Thread {i+1}: duplicate, incomplete, unsupported or unreconciled log; inspect locally') from None
        reports.append({'role':'parent' if i==0 else 'worker','calls':r['calls'],'turns':turns,'quality':r['quality'],'usage':r['usage']})
    total=usage.decorate(usage.add([r['usage'] for r in reports]))
    return {'threads':len(reports),'workers':len(workers),'calls':sum(r['calls'] for r in reports) if all(type(r['calls']) is int for r in reports) else None,'usage':total,'by_thread':reports,'scope':'explicit full thread logs; completeness of supplied set and absence of runtime cross-thread aggregation are not verified; not a quota estimate'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--parent',required=True,type=Path);p.add_argument('--worker',action='append',default=[],type=Path);a=p.parse_args()
    try: print(json.dumps(aggregate(a.parent,a.worker),indent=2));return 0
    except ValueError as e: print(f'REVIEW_REQUIRED: {e}',file=sys.stderr);return 2


if __name__=='__main__': sys.exit(main())

"""Collect reconciled Codex turn metrics into a private registry; summarize without LLM calls."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import statistics
import sys
import tempfile
import uuid
from datetime import datetime, timezone

import usage

ROOT = Path(__file__).resolve().parents[2]
METRICS = ('input_tokens','cached_input_tokens','uncached_input_tokens','output_tokens',
           'reasoning_output_tokens','total_tokens','cache_hit_percent')
GROUP = ('task','variant','client','daemon','model','effort')
LABEL = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\Z')


def private_registry(path, root=ROOT):
    p=Path(path).expanduser().absolute()
    root=Path(root).resolve()
    for x in (p,*p.parents):
        if x.is_symlink() or (x.exists() and getattr(x.lstat(),'st_file_attributes',0)&0x400):
            raise ValueError('Linked registry path is not allowed')
    p=p.resolve()
    if p.is_relative_to(root) or any(x.name.lower() in ('htdocs','wwwroot','xampp-old','.codex') or (x/'.git').exists() for x in p.parents):
        raise ValueError('Registry must be outside any Git checkout, webroot and Codex session store')
    if p.suffix.lower()!='.json': raise ValueError('Registry must be a .json file')
    return p


def locate(session_id, codex_home):
    sid=str(uuid.UUID(session_id))
    if sid!=session_id.lower(): raise ValueError('Use the exact hyphenated session UUID')
    folder=Path(codex_home)/'sessions'
    logs=[p for p in folder.rglob(f'rollout-*-{sid}.jsonl') if p.is_file()]
    if len(logs)!=1: raise ValueError(f'Session absent or ambiguous ({len(logs)} matches); use exact session ID')
    return logs[0],sid


def clean_label(s):
    if not LABEL.fullmatch(s): raise ValueError('Labels must be short identifiers: letters, digits, dot, underscore, hyphen')
    return s


def build_record(log, sid, n):
    # Never export prompt/response, file path, UUID, raw logs or arbitrary runtime metadata.
    # Completed turn is required; do not accidentally register an in-flight turn.
    turn=0; completed=set(); active=False
    with Path(log).open(encoding="utf-8-sig") as f:
        for line in f:
            if not line.strip(): continue
            event=json.loads(line)
            payload=event.get("payload", {}) if isinstance(event,dict) else {}
            if not isinstance(payload,dict): continue
            if payload.get("type")=="task_started":
                turn+=1; active=True
            elif payload.get("type")=="task_complete" and active:
                completed.add(turn); active=False
    if n.turn not in completed:
        raise ValueError("Requested turn has no completion marker; finish the session first")
    r=usage.summarize(log)
    if r['quality']!='reconciled' or r['issues'] or r['invalid_lines']:
        raise ValueError('Metrics not reconciled; inspect usage.py locally; no registry write')
    row=next((x for x in r['turns'] if x['turn']==n.turn),None)
    if not row: raise ValueError('Requested turn unavailable')
    rt=row.get('runtime',{})
    if rt.get('model')!=n.model or rt.get('effort')!=n.effort:
        raise ValueError('Runtime model/effort mismatch or absent; inspect /status and usage.py')
    for k in ('input_tokens','cached_input_tokens','uncached_input_tokens','output_tokens','total_tokens'):
        if type(row['usage'].get(k)) is not int or row['usage'][k]<0:
            raise ValueError('Missing or invalid required metric: '+k)
    if type(row.get('calls')) is not int or row['calls']<1: raise ValueError('Missing call count')
    if not row.get('last_call_usage') or type(row['last_call_usage'].get('input_tokens')) is not int:
        raise ValueError('Missing last input count')
    if n.turn<1: raise ValueError('Turn must be positive')
    if n.duration is not None and (not math.isfinite(n.duration) or n.duration<0): raise ValueError('Invalid duration')
    # Stable deduplication independent of changes to later turns in the same file.
    key=hashlib.sha256(f'{sid}:{n.turn}'.encode()).hexdigest()
    rec={k:clean_label(getattr(n,k)) for k in GROUP}
    rec.update({'run_key':key,'recorded_utc':datetime.now(timezone.utc).isoformat(),
                'turn':n.turn,'review':n.review,'duration_seconds':n.duration,
                'calls':row['calls'],'last_input_tokens':row['last_call_usage']['input_tokens'],
                'metrics':{k:row['usage'].get(k) for k in METRICS}})
    return rec


def load(p):
    if not p.exists(): return {'schema':1,'runs':[]}
    obj=json.loads(p.read_text(encoding='utf-8-sig'))
    if not isinstance(obj,dict) or obj.get('schema')!=1 or not isinstance(obj.get('runs'),list): raise ValueError('Unknown registry schema')
    keys=set()
    for row in obj['runs']:
        if not isinstance(row,dict) or any(k not in row for k in (*GROUP,'run_key','review','calls','metrics','last_input_tokens','duration_seconds')):
            raise ValueError('Invalid registry row')
        if not isinstance(row['run_key'],str) or not re.fullmatch(r'[0-9a-f]{64}',row['run_key']) or row['run_key'] in keys:
            raise ValueError('Invalid or duplicate registry key')
        keys.add(row['run_key'])
        for k in GROUP: clean_label(row[k])
        if row['review'] not in ('pass','fail','pending'): raise ValueError('Invalid review value')
        if not isinstance(row['metrics'],dict): raise ValueError('Invalid registry metrics')
        for k in METRICS:
            v=row['metrics'].get(k)
            if v is not None and (type(v) not in (int,float) or not math.isfinite(v) or v<0): raise ValueError('Invalid metric')
        for k in ('calls','last_input_tokens','duration_seconds'):
            v=row[k]
            if v is not None and (type(v) not in (int,float) or not math.isfinite(v) or v<0): raise ValueError('Invalid measure')
    return obj


def register(p, record):
    p.parent.mkdir(parents=True,exist_ok=True)
    lock=p.with_suffix(p.suffix+'.lock')
    # Refuse concurrent writer; a stale lock requires operator review.
    with lock.open('x'):
        pass
    try:
        data=load(p)
        if any(x['run_key']==record['run_key'] for x in data['runs']):
            raise ValueError('Session/turn already recorded; no duplicate added')
        data['runs'].append(record)
        fd,tmp=tempfile.mkstemp(prefix='.benchmark-',dir=p.parent)
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as f:
                json.dump(data,f,indent=2,ensure_ascii=False); f.write('\n'); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,p)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
    finally:
        lock.unlink()


def stats(values):
    v=[x for x in values if x is not None]
    return {'n':len(v),'median':statistics.median(v) if v else None,
            'min':min(v) if v else None,'max':max(v) if v else None}


def summarize(data):
    groups={}
    for r in data['runs']:
        groups.setdefault(tuple(r[k] for k in GROUP),[]).append(r)
    out=[]
    for key,rs in sorted(groups.items()):
        passed=[r for r in rs if r['review']=='pass']
        result={**dict(zip(GROUP,key)), 'runs':len(rs), 'passed':len(passed),
                'failed':sum(r['review']=='fail' for r in rs),'pending':sum(r['review']=='pending' for r in rs),
                'insufficient_repetitions':len(passed)<3}
        result['statistics']={k:stats([r['metrics'].get(k) for r in passed]) for k in METRICS}
        for k in ('calls','last_input_tokens','duration_seconds'):
            result['statistics'][k]=stats([r[k] for r in passed])
        out.append(result)
    return {'groups':out,'note':'Only operator-reviewed PASS runs enter statistics. Separate task/client/daemon/model/effort/variant. Cache conditions may differ; tokens are not Plus quota or cost.'}


def compare(data, baseline, candidate):
    # Compare one pair of groups for identical task/runtime except variant; no pooling across models.
    a=[g for g in data['groups'] if g['variant']==baseline]
    b=[g for g in data['groups'] if g['variant']==candidate]
    if len(a)!=1 or len(b)!=1: raise ValueError('Comparison needs exactly one group per named variant')
    x,y=a[0],b[0]
    if any(x[k]!=y[k] for k in GROUP if k!='variant'): raise ValueError('Non-comparable task/client/daemon/model/effort')
    deltas={}
    for k in x['statistics']:
        u,v=x['statistics'][k]['median'],y['statistics'][k]['median']
        deltas[k]={'baseline_median':u,'candidate_median':v,'delta':v-u if u is not None and v is not None else None,
                   'percent':round(100*(v-u)/u,2) if u not in (None,0) and v is not None else None}
    return {'baseline':baseline,'candidate':candidate,'insufficient_repetitions':x['insufficient_repetitions'] or y['insufficient_repetitions'],
            'median_deltas':deltas,'note':data['note']}


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--registry',required=True,help='Private JSON outside Git/webroot')
    sp=a.add_subparsers(dest='command',required=True)
    c=sp.add_parser('collect',help='Collect one completed, explicitly identified turn')
    c.add_argument('--session-id',required=True);c.add_argument('--turn',type=int,required=True)
    c.add_argument('--codex-home',default=os.environ.get('CODEX_HOME') or str(Path.home()/'.codex'))
    for k in ('task','variant','client','model','effort'): c.add_argument('--'+k,required=True)
    c.add_argument('--daemon',choices=['on','off','unknown'],required=True)
    c.add_argument('--duration',type=float);c.add_argument('--review',choices=['pass','fail','pending'],required=True)
    s=sp.add_parser('summary');s.add_argument('--format',choices=['json','csv'],default='json')
    d=sp.add_parser('compare');d.add_argument('--baseline',required=True);d.add_argument('--candidate',required=True)
    ref=sp.add_parser('compare-reference',help='Compare candidate with a separate historical reference; never import into registry');ref.add_argument('--reference',required=True);ref.add_argument('--baseline',required=True);ref.add_argument('--candidate',required=True)
    n=a.parse_args()
    try:
        p=private_registry(n.registry)
        if n.command=='collect':
            log,sid=locate(n.session_id,n.codex_home); rec=build_record(log,sid,n);register(p,rec)
            # Output excludes the deduplication hash too.
            print(json.dumps({k:v for k,v in rec.items() if k!='run_key'},indent=2)); return 0
        data=summarize(load(p))
        if n.command=='compare': data=compare(data,n.baseline,n.candidate)
        elif n.command=='compare-reference':
            historical=summarize(load(Path(n.reference)))
            data=compare({'groups':historical['groups']+[g for g in data['groups'] if g['variant']==n.candidate], 'note':data['note']+' Historical reference is one observed run, not a replicated baseline.'},n.baseline,n.candidate)
        if n.command=='summary' and n.format=='csv':
            cols=(*GROUP,'runs','passed','failed','pending','insufficient_repetitions')
            fields=(*METRICS,'calls','last_input_tokens','duration_seconds')
            w=csv.writer(sys.stdout,lineterminator='\n'); w.writerow([*cols,*[f'{k}_{s}' for k in fields for s in ('n','median','min','max')]])
            for g in data['groups']: w.writerow([*[g[k] for k in cols],*[g['statistics'][k][s] for k in fields for s in ('n','median','min','max')]])
        else: print(json.dumps(data,indent=2))
    except (OSError,ValueError,TypeError,KeyError) as e:
        # Do not echo raw JSON, paths or private log contents in errors.
        if isinstance(e,OSError): print('ERROR: local filesystem operation failed (check path, permissions or lock)',file=sys.stderr)
        elif isinstance(e,json.JSONDecodeError): print('ERROR: invalid registry JSON',file=sys.stderr)
        else: print('ERROR: '+str(e),file=sys.stderr)
        return 2
    return 0

if __name__=='__main__': sys.exit(main())

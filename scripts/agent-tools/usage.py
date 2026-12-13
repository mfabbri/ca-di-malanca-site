"""Read only aggregate token metrics; never export prompts, tools, or identifiers."""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

FIELDS = ('input_tokens', 'cached_input_tokens', 'cache_write_input_tokens',
          'output_tokens', 'reasoning_output_tokens', 'total_tokens')


def metric(obj):
    obj = obj if isinstance(obj, dict) else {}
    result = {k: obj.get(k) if type(obj.get(k)) is int and obj[k] >= 0 else None for k in FIELDS}
    if result['total_tokens'] is None and result['input_tokens'] is not None and result['output_tokens'] is not None:
        result['total_tokens'] = result['input_tokens'] + result['output_tokens']
    return result


def add(items):
    return {k: sum(x[k] for x in items) if items and all(x[k] is not None for x in items) else None for k in FIELDS}


def decorate(m):
    m = dict(m)
    i, c = m['input_tokens'], m['cached_input_tokens']
    m['uncached_input_tokens'] = i-c if i is not None and c is not None and c <= i else None
    m['cache_hit_percent'] = round(100*c/i, 4) if i and c is not None and c <= i else None
    return m


def differs(a,b):
    return any(a[k] is not None and b[k] is not None and a[k] != b[k] for k in FIELDS)


def invalid_metric(m):
    i,c,o,r,t = (m[k] for k in ('input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens','total_tokens'))
    return ((i is not None and c is not None and c>i) or
            (o is not None and r is not None and r>o) or
            (i is not None and o is not None and t is not None and i+o!=t))


def safe_runtime(p):
    model = p.get('model')
    effort = p.get('effort', p.get('reasoning_effort', p.get('model_reasoning_effort')))
    # Only known model-shaped identifiers and effort vocabulary; never arbitrary metadata.
    return {'model':model if isinstance(model,str) and re.fullmatch(r'gpt-[a-zA-Z0-9.-]{1,60}',model) else None,
            'effort':effort if effort in ('none','minimal','low','medium','high','xhigh','max','ultra') else None}


def summarize(path):
    primary=[]; mirrors=[]; legacy=[]; invalid=0; duplicates=0; errors=[]; seen={}; turn=0; active=False; runtime={}; current_runtime={}; markers=0; context_windows=set()
    def flag(code):
        if code not in errors: errors.append(code)
    with Path(path).open(encoding='utf-8-sig') as f:
        for line in f:
            if not line.strip(): continue
            try: e=json.loads(line)
            except ValueError: invalid+=1; continue
            if not isinstance(e,dict): invalid+=1; continue
            typ=e.get('type'); p=e.get('payload'); p=p if isinstance(p,dict) else {}; pt=p.get('type')
            if typ=='turn_context' or pt=='thread_settings_applied':
                observation=safe_runtime(p)
                if observation['model'] is not None and observation['model']!=current_runtime.get('model'):
                    current_runtime.pop('effort',None)
                current_runtime.update({k:v for k,v in observation.items() if v is not None})
                if active: runtime.setdefault(turn,{}).update(current_runtime)
            if pt=='task_started':
                turn+=1; active=True; markers+=1; runtime[turn]=dict(current_runtime)
            elif pt=='task_complete':
                active=False
            if typ=='token_usage_record' or (typ=='event_msg' and pt=='token_count') or typ=='turn.completed':
                ordinal=e.get('ordinal')
                if type(ordinal) is int:
                    key=(typ,ordinal)
                    if key in seen:
                        if seen[key]!=(e.get('usage') if typ=='turn.completed' else p): flag('conflicting_duplicate_ordinal')
                        else: duplicates+=1
                        continue
                    seen[key]=e.get('usage') if typ=='turn.completed' else p
                if typ=='token_usage_record':
                    record=(turn or 1,metric(p.get('usage')),metric(p.get('turn_token_usage')),metric(p.get('thread_token_usage')))
                    # Cumulative thread counter also detects duplicate records with a new/missing ordinal.
                    if primary and record[3]['total_tokens'] is not None and record[3]==primary[-1][3] and record[1]['total_tokens']:
                        if record==primary[-1]: duplicates+=1
                        else: flag('conflicting_repeated_thread_counter')
                        continue
                    primary.append(record)
                elif typ=='event_msg':
                    info=p.get('info'); info=info if isinstance(info,dict) else {}
                    window=info.get('model_context_window')
                    if type(window) is int and window>0: context_windows.add(window)
                    if isinstance(info.get('total_token_usage'),dict): mirrors.append((turn or 1,metric(info['total_token_usage']),metric(info.get('last_token_usage'))))
                else:
                    legacy.append(metric(e.get('usage')))
    rows=[]; source='none'; session=add([]); last_call=None
    if primary:
        source='token_usage_record'; running={k:0 for k in FIELDS}; per={}; per_totals={}; snapshots=[]
        # If turn markers are absent, do not claim a per-turn breakdown for multiple calls.
        for t,u,tu,th in primary:
            running=add([running,u]); per.setdefault(t,[]).append(u); per_totals[t]=add([per_totals.get(t,{k:0 for k in FIELDS}),u]); snapshots.append((running,u))
            if differs(running,th): flag('thread_counter_mismatch')
            if markers and differs(per_totals[t],tu): flag('turn_counter_mismatch')
            if invalid_metric(u): flag('invalid_token_relationship')
        session=running; last_call=decorate(primary[-1][1])
        if mirrors and differs(session,mirrors[-1][1]): flag('mirror_total_mismatch')
        # Reconcile intermediate mirrors, allowing identical snapshots but never adding them.
        pos=0
        for _,total,last in mirrors:
            if total['total_tokens'] is None: flag('mirror_missing_total'); continue
            while pos<len(snapshots) and (snapshots[pos][0]['total_tokens'] is not None and snapshots[pos][0]['total_tokens']<total['total_tokens']): pos+=1
            if pos>=len(snapshots) or differs(snapshots[pos][0],total): flag('mirror_snapshot_mismatch')
            elif differs(snapshots[pos][1],last): flag('mirror_last_usage_mismatch')
        if markers or len(primary)==1:
            rows=[{'turn':t,'calls':len(us),'runtime':runtime.get(t,{}),'usage':decorate(add(us)), 'last_call_usage':decorate(us[-1])} for t,us in sorted(per.items())]
        else: flag('turn_boundaries_unknown')
        if legacy: flag('mixed_legacy_events_not_added')
    elif mirrors:
        source='token_count_cumulative'; session=mirrors[-1][1]; previous={k:0 for k in FIELDS}; per={}; calls={}
        for t,total,last in mirrors:
            if total==previous: duplicates+=1; continue
            delta={k:total[k]-previous[k] if total[k] is not None and previous[k] is not None else None for k in FIELDS}
            if any(v is not None and v<0 for v in delta.values()):
                flag('nonmonotonic_cumulative_counter'); delta={k:v if v is None or v>=0 else None for k,v in delta.items()}
            if differs(delta,last): flag('last_counter_mismatch')
            if invalid_metric(delta): flag('invalid_token_relationship')
            per.setdefault(t,[]).append(delta); calls[t]=calls.get(t,0)+1; previous=total; last_call=decorate(delta)
        if markers or len(mirrors)==1:
            rows=[{'turn':t,'calls':calls[t],'runtime':runtime.get(t,{}),'usage':decorate(add(us)), 'last_call_usage':decorate(us[-1])} for t,us in sorted(per.items())]
        else: flag('turn_boundaries_unknown')
        if legacy: flag('mixed_legacy_events_not_added')
    elif legacy:
        source='turn.completed'; session=add(legacy)
        rows=[{'turn':n,'calls':None,'runtime':{},'usage':decorate(u)} for n,u in enumerate(legacy,1)]
    if invalid: flag('invalid_json_lines')
    if invalid_metric(session): flag('invalid_token_relationship')
    if source=='none': flag('no_recognized_usage')
    if any(session[k] is None for k in ('input_tokens','cached_input_tokens','output_tokens','total_tokens')): flag('missing_core_metrics')
    return {'source':source,'quality':'review_required' if errors else 'reconciled' if primary and mirrors else 'single_source',
            'issues':errors,'invalid_lines':invalid,'duplicate_events':duplicates,'task_started_events':markers,'turn_count':len(rows) if rows else None,
            'observed_context_windows':sorted(context_windows),'last_call_usage':last_call,
            'calls':len(primary) if primary else sum(r['calls'] or 0 for r in rows) if mirrors and rows else None,
            'usage':decorate(session),'turns':rows}


def selected(report, turn):
    if turn is None: return report['usage']
    return next((r['usage'] for r in report['turns'] if r['turn']==turn),None)


def main():
    a=argparse.ArgumentParser(description=__doc__); a.add_argument('jsonl'); a.add_argument('--turn',type=int); a.add_argument('--compare'); a.add_argument('--format',choices=('json','csv'),default='json'); n=a.parse_args()
    r=summarize(n.jsonl); m=selected(r,n.turn)
    if m is None: a.error('Requested turn unavailable; inspect session report')
    out={'turn':n.turn,'selected_usage':m,'report':r}
    if n.compare:
        b=summarize(n.compare); bm=selected(b,n.turn)
        if bm is None: a.error('Requested comparison turn unavailable')
        out['comparison']={'report':b,'selected_usage':bm,'delta_other_minus_current':{k:round(bm[k]-m[k],4) if bm[k] is not None and m[k] is not None else None for k in m}}
    if n.format=='json': print(json.dumps(out,indent=2))
    else:
        w=csv.writer(sys.stdout,lineterminator='\n'); w.writerow(['variant','turn','quality',*m.keys()]); w.writerow(['current',n.turn,r['quality'],*m.values()]);
        if n.compare: w.writerow(['other',n.turn,b['quality'],*bm.values()])
    return 2 if r['issues'] or (n.compare and b['issues']) else 0

if __name__=='__main__': sys.exit(main())

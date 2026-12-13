"""Read-only roadmap packet. No Git, subprocess, network or writes."""
import argparse
import json
from pathlib import Path
import re
import sys

CURRENT = 'docs/current-next-increment.md'
ROADMAP = 'docs/roadmap.md'
SKILL = '.agents/skills/cdm-roadmap-selector/SKILL.md'
ID = re.compile(r'(?<![A-Za-z0-9])T\d{2}[a-z]?(?![A-Za-z0-9])', re.I)
HEADING = re.compile(r'^ {0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')


def read(root, rel):
    p = root / rel
    if not p.resolve().is_relative_to(root):
        raise ValueError(f'Source outside repository: {rel}')
    for x in [p, *p.parents]:
        if x == root:
            break
        if x.is_symlink() or (x.exists() and getattr(x.lstat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError(f'Linked source: {rel}')
    if p.stat().st_size > 2_000_000:
        raise ValueError(f'Source too large: {rel}')
    return p.read_text(encoding='utf-8-sig')


def headings(text):
    """ATX headings outside fenced code blocks; each section ends at next same/higher heading."""
    lines = text.splitlines()
    result = []
    fence = None
    for i, line in enumerate(lines):
        f = FENCE.match(line)
        if fence:
            if f and f[1][0] == fence[0] and len(f[1]) >= fence[1] and not f[2].strip():
                fence = None
            continue
        if f:
            fence = (f[1][0], len(f[1]))
            continue
        h = HEADING.match(line)
        if h:
            result.append((i, len(h[1]), h[2].strip()))
    if fence:
        raise ValueError('Unclosed Markdown fence; use targeted source review')
    return lines, result


def section(lines, hs, item):
    start, level, title = item
    end = next((i for i, lev, _ in hs if i > start and lev <= level), len(lines))
    return {'heading': title, 'start_line': start + 1, 'end_line': end,
            'text': '\n'.join(lines[start:end]).strip()}


def extract(root, increment=None):
    """Keep the complete current-state document and exact selected roadmap section.
    No inferred state, no clipping of gates. Multiple tracks remain explicit.
    """
    root = Path(root).resolve()
    if not (root / '.git').exists():
        raise ValueError('Run from repository root (or specify --repo)')
    skill = read(root, SKILL)
    current = read(root, CURRENT)
    roadmap = read(root, ROADMAP)
    cl, ch = headings(current)
    nxt = [h for h in ch if h[1] == 2 and h[2].casefold() == 'prossimo passo']
    if len(nxt) != 1:
        raise ValueError(f'{CURRENT}: expected exactly one ## Prossimo passo; inspect source')
    next_section = section(cl, ch, nxt[0])
    ids = list(dict.fromkeys(m.group().upper() for m in ID.finditer(next_section['text'])))
    if not increment and not ids:
        raise ValueError('No explicit increment ID in Prossimo passo; review source or pass --increment')
    chosen = increment.upper() if increment else ids[0]
    if not ID.fullmatch(chosen):
        raise ValueError('Invalid increment ID')
    rl, rh = headings(roadmap)
    # Require an exact top-level ID, not matches inside another section or code block.
    matched = [h for h in rh if h[1] == 2 and set(m.group().upper() for m in ID.finditer(h[2])) == {chosen}]
    # The roadmap table is useful even if no narrative section has been authored.
    # Only lines outside fenced blocks count. Duplicate rows fail closed.
    fence = None
    rows = []
    for i, line in enumerate(rl):
        f = FENCE.match(line)
        if fence:
            if f and f[1][0] == fence[0] and len(f[1]) >= fence[1] and not f[2].strip(): fence = None
            continue
        if f:
            fence = (f[1][0], len(f[1])); continue
        if re.match(r'^\s*\|\s*'+re.escape(chosen)+r'\s*\|', line, re.I):
            rows.append({'line': i+1, 'text': line})
    if len(matched)>1 or len(rows)!=1:
        raise ValueError(f'{ROADMAP}: ambiguous/missing authoritative row or heading for {chosen}; inspect source')
    part = section(rl,rh,matched[0]) if matched else None
    # Preserve the non-table introduction and global gate text around the authoritative table.
    # Exclude rows for unrelated increments; never replace the global rules with inferred summaries.
    prefix_end = next((i for i,lev,_ in rh if lev==2),len(rl))
    preamble = "\n".join(line for line in rl[:prefix_end] if not line.lstrip().startswith("|")).strip()
    if rows[0]["line"] > prefix_end:
        raise ValueError(f"{ROADMAP}: row not in recognized leading table; inspect source")
    return {
        'task':'roadmap-assessment', 'selected_increment':chosen,
        'selection':'explicit_operator_id' if increment else 'first_id_in_documented_next_step',
        'mentioned_in_next_step':ids,
        'selection_note': 'First mention is not a priority decision; other tracks may be equally relevant. Review next-step text; expand only if needed.' if len(ids)>1 and not increment else 'Selection is documentary, not an authorization or verification of live state.',
        'sources': [
            {'path': SKILL, 'text': skill.strip()},
            {'path': CURRENT, 'text': current.strip()},
            {'path': ROADMAP, 'global_text': preamble, 'row': rows[0], 'section': part}],
        'limitations': 'Read-only documentary packet. Full current state and constraints retained. Detailed referenced documents not opened. No new permission, live check or historical inference. If a necessary gate or fact is missing, inspect its exact source.',
    }


def render(p):
    out = [f"TASK PACKET | {p['task']} | candidate {p['selected_increment']}",
           f"Selection: {p['selection']} | next-step IDs: {', '.join(p['mentioned_in_next_step'])}", p['selection_note']]
    for src in p['sources']:
        out.append(f"\n--- {src['path']} ---")
        if 'text' in src: out.append(src['text'])
        else:
            out.append(src['global_text'])
            out.append(f"Table line {src['row']['line']}: {src['row']['text']}")
            s=src['section']
            out.append(f"Lines {s['start_line']}-{s['end_line']}:\n{s['text']}" if s else 'No exact narrative heading; table row only. Review source if needed.')
    out.append(p['limitations'])
    return '\n'.join(out)


def main():
    # Codex tool capture and JSON consumers expect UTF-8, including on Windows.
    if hasattr(sys.stdout,"reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--repo', default=str(Path(__file__).resolve().parents[2]))
    a.add_argument('--task', choices=['roadmap'], default='roadmap')
    a.add_argument('--increment'); a.add_argument('--max-chars', type=int, default=16000)
    a.add_argument('--format', choices=['text','json'], default='text')
    n=a.parse_args()
    try:
        if not 2000 <= n.max_chars <= 50000: raise ValueError('max-chars must be 2000..50000')
        packet=extract(n.repo,n.increment)
        text=json.dumps(packet,ensure_ascii=False,indent=2) if n.format=='json' else render(packet)
        if len(text)>n.max_chars:
            raise ValueError(f'Packet exceeds character budget ({len(text)} > {n.max_chars}); no partial packet emitted. Review exact sources or explicitly raise budget.')
        print(text)
    except (OSError,ValueError) as e:
        print(f'REVIEW_REQUIRED: {e}. Sources: {CURRENT}, {ROADMAP}, {SKILL}. No state inferred.',file=sys.stderr)
        return 2
    return 0

if __name__=='__main__': sys.exit(main())

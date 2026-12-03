"""Build AI OS dashboard data from real Claude Fable 5.2 Code activity.

Reads the local Claude Fable 5.2 Code home (default ~/.claude), extracts
projects, sessions, prompts, skills, agents, commands, plans and memory files,
then writes brain.json / panels.json / config.json / routines.json in the shape
the dashboard expects. Optionally enriches labels and summaries through the
Anthropic Messages API (Avello Gateway by default) with an on-disk cache.

Usage:
    python3 build_real_data.py --mode sample --tz America/Maceio
    python3 build_real_data.py --enrich --model claude-sonnet-5 --limit 40
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parent
KINDS = ['root', 'area', 'project', 'state', 'skill', 'memory', 'note', 'handoff',
         'spec', 'plan', 'research', 'dash', 'script', 'vault', 'routine', 'hook',
         'app', 'host', 'run']
LAYERS = ['core', 'memory', 'skills', 'routines', 'apps', 'runs']
MAX_NODES = 5000
MAX_LINKS = 20000

SECRET_PATTERNS = [
    (re.compile(r'sk-[A-Za-z0-9_\-]{12,}'), '<KEY>'),
    (re.compile(r'(?i)(authorization\s*:\s*bearer\s+)\S+'), r'\1<KEY>'),
    (re.compile(r'(?i)((?:api[_-]?key|auth[_-]?token|access[_-]?token|password|secret)\s*[=:]\s*)\S+'), r'\1<KEY>'),
    (re.compile(r'(?i)\b(?:ghp|gho|github_pat)_[A-Za-z0-9_]{16,}'), '<KEY>'),
    (re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----', re.S), '<KEY>'),
    (re.compile(r'(?i)(x-api-key\s*:\s*)\S+'), r'\1<KEY>'),
]


def scrub(text: str) -> str:
    """Remove credential-shaped strings before anything leaves the machine."""
    if not text:
        return ''
    for pattern, repl in SECRET_PATTERNS:
        text = pattern.sub(repl, text)
    return text


def safe_name(text: str) -> str:
    cleaned = re.sub(r'[^A-Za-z0-9._-]+', '-', text).strip('-')
    return cleaned[:80] or 'item'


def short(text: str, limit: int = 120) -> str:
    text = re.sub(r'\s+', ' ', (text or '')).strip()
    return text[:limit]


def strip_markup(text: str) -> str:
    """Remove pasted-content blocks and XML-ish tags from prompt text.

    A Claude Fable 5.2 Code prompt often carries the pasted template verbatim
    (<pasted_content id="..."> ... </pasted_content>). That is noise on a
    dashboard card, so the block is dropped and only the user's own words
    survive.
    """
    # The closing tag may carry the same id attribute: </pasted_content id="cf11">.
    text = re.sub(r'<pasted_content\b[^>]*>.*?</pasted_content\b[^>]*>', ' ', text or '', flags=re.S | re.I)
    text = re.sub(r'</?(?:pasted_content|command-name|command-message|command-args|local-command-\w+)\b[^>]*>',
                  ' ', text, flags=re.I)
    text = re.sub(r'<[^>]{1,80}>', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# --------------------------------------------------------------------------
# Source extraction
# --------------------------------------------------------------------------

class Session:
    """One Claude Fable 5.2 Code session: a .jsonl transcript plus its metadata."""
    __slots__ = ('sid', 'project_dir', 'path', 'title', 'prompts', 'tools',
                 'agents', 'files', 'started', 'ended', 'cost', 'models',
                 'duration', 'tokens_out')

    def __init__(self, sid, project_dir, path):
        self.sid = sid
        self.project_dir = project_dir
        self.path = path
        self.title = ''
        self.prompts = []
        self.tools = []
        self.agents = []
        self.files = []
        self.started = None
        self.ended = None
        self.cost = 0.0
        self.models = Counter()
        self.duration = 0
        self.tokens_out = 0

    @property
    def model(self) -> str:
        return self.models.most_common(1)[0][0] if self.models else ''


def project_label(name: str) -> str:
    """Claude Fable 5.2 Code flattens '/' into '-'. Recover a readable name."""
    if not name.startswith('-'):
        return name
    parts = [p for p in name.split('-') if p]
    if not parts:
        return name
    tail = parts[-1]
    label = tail.replace('-', ' ').strip()
    return label.title() if label else 'Workspace'


def is_ephemeral_area(label: str) -> bool:
    """True for throwaway workspace directories: random ids, 'old', numbers.

    Claude Fable 5.2 Code creates a directory per workspace path. Ad-hoc ones
    (a temp folder, a bare hash, a stray digit) carry no meaning as an area of
    work, so they are folded into one 'sessions' area instead of becoming
    twenty-one meaningless rings on the graph.
    """
    slug = label.lower().strip()
    if not slug:
        return True
    if slug in {'old', 'new', 'tmp', 'temp', 'test', 'workspace', 'default'}:
        return True
    if slug.isdigit():
        return True
    if len(slug) >= 16 and re.fullmatch(r'[0-9a-f]+', slug):
        return True
    if len(slug) >= 12 and re.fullmatch(r'[0-9a-z]+', slug) and any(c.isdigit() for c in slug) \
            and any(c.isalpha() for c in slug):
        # Random-looking mixed alphanumeric id.
        return True
    return False


def area_for(label: str) -> str:
    return 'sessions' if is_ephemeral_area(label) else area_key(label)


def area_key(label: str) -> str:
    return safe_name(label.lower())


def read_session(path: Path, session: Session) -> None:
    """Stream a transcript and collect the facts the dashboard can show."""
    try:
        with path.open('r', encoding='utf-8', errors='replace') as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except (ValueError, TypeError):
                    continue
                if not isinstance(record, dict):
                    continue
                kind = record.get('type')
                stamp = record.get('timestamp')
                if isinstance(stamp, str):
                    parsed = parse_ts(stamp)
                    if parsed:
                        if session.started is None or parsed < session.started:
                            session.started = parsed
                        if session.ended is None or parsed > session.ended:
                            session.ended = parsed
                if kind == 'ai-title':
                    title = record.get('aiTitle')
                    if isinstance(title, str) and title.strip():
                        session.title = title.strip()
                elif kind == 'user':
                    text = extract_user_text(record)
                    if text and not text.startswith('<') and is_human_prompt(text):
                        session.prompts.append(text)
                elif kind == 'assistant':
                    collect_assistant(record, session)
                elif kind == 'cost-state':
                    cost = record.get('totalCostUSD')
                    if isinstance(cost, (int, float)):
                        session.cost = float(cost)
                    duration = record.get('totalDuration')
                    if isinstance(duration, (int, float)):
                        session.duration = int(duration // 1000)
                    usage = record.get('modelUsage')
                    if isinstance(usage, dict):
                        for model, stats in usage.items():
                            if not isinstance(stats, dict):
                                continue
                            session.models[model] += int(stats.get('outputTokens') or 0)
                            session.tokens_out += int(stats.get('outputTokens') or 0)
                elif kind == 'tools-used':
                    tools = record.get('tools')
                    if isinstance(tools, list):
                        session.tools.extend(str(t) for t in tools)
                elif kind == 'agent-name':
                    name = record.get('agentName')
                    if isinstance(name, str) and name:
                        session.agents.append(name)
                elif kind == 'file-history-delta':
                    rel = record.get('trackingPath')
                    if isinstance(rel, str) and rel:
                        session.files.append(rel)
    except OSError:
        return


NOISE_PREFIXES = (
    'Base directory for this skill',
    'Caveat: The messages below',
    'This session is being continued',
    'Please continue the conversation',
    'API Error',
    'You have N weighted tokens left',
    # Harness bookkeeping, not work: slash commands and local-command notes.
    'The command below was run directly in Claude Fable 5.2 Code',
    '<command-name>',
    '<local-command',
    'The user opened the file',
    'This is the transcript of a Claude Fable 5.2 Code session',
)


def is_human_prompt(text: str) -> bool:
    """Keep only what a person actually typed.

    Transcripts also carry harness noise: skill wrappers, continuation
    boilerplate and API errors. Those are not work, so they stay out of the
    graph.
    """
    stripped = text.strip()
    if not stripped:
        return False
    if stripped.startswith(NOISE_PREFIXES):
        return False
    if len(stripped) < 12:
        return False
    # A prompt that opens with the harness caveat and then only repeats it
    # carries no user intent.
    if stripped.startswith('The command below was run directly in Claude Fable 5.2 Code'):
        return False
    return True


def extract_user_text(record: dict) -> str:
    message = record.get('message')
    if not isinstance(message, dict):
        return ''
    content = message.get('content')
    if isinstance(content, str):
        return strip_markup(content)
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get('type') == 'text':
                value = block.get('text')
                if isinstance(value, str):
                    parts.append(value)
        return strip_markup('\n'.join(parts))
    return ''


def collect_assistant(record: dict, session: Session) -> None:
    message = record.get('message')
    if not isinstance(message, dict):
        return
    content = message.get('content')
    if not isinstance(content, list):
        return
    for block in content:
        if not isinstance(block, dict) or block.get('type') != 'tool_use':
            continue
        name = block.get('name')
        if isinstance(name, str):
            session.tools.append(name)
        payload = block.get('input')
        if isinstance(payload, dict):
            for key in ('file_path', 'path', 'notebook_path'):
                value = payload.get(key)
                if isinstance(value, str) and value:
                    session.files.append(value)


def parse_ts(stamp: str):
    text = stamp.replace('Z', '+00:00')
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def collect_sessions(source: Path, max_sessions: int, max_bytes: int):
    projects_dir = source / 'projects'
    sessions = []
    if not projects_dir.is_dir():
        return sessions
    for project in sorted(projects_dir.iterdir()):
        if not project.is_dir():
            continue
        for path in sorted(project.glob('*.jsonl')):
            try:
                size = path.stat().st_size
            except OSError:
                continue
            if size > max_bytes:
                continue
            session = Session(path.stem, project.name, path)
            read_session(path, session)
            if session.prompts or session.title:
                sessions.append(session)
    sessions.sort(key=lambda s: (s.ended or s.started or datetime.min.replace(tzinfo=timezone.utc)),
                  reverse=True)
    return sessions[:max_sessions] if max_sessions else sessions


def collect_memory_files(source: Path):
    out = []
    projects_dir = source / 'projects'
    if not projects_dir.is_dir():
        return out
    for project in sorted(projects_dir.iterdir()):
        memory = project / 'memory'
        if not memory.is_dir():
            continue
        for path in sorted(memory.glob('*.md')):
            out.append((project.name, path))
    return out


def collect_catalog(source: Path):
    skills, agents, commands = [], [], []
    sk = source / 'skills'
    if sk.is_dir():
        for path in sorted(sk.glob('*/SKILL.md')):
            head = read_frontmatter(path)
            skills.append({'name': path.parent.name,
                           'description': head.get('description', '')})
    ag = source / 'agents'
    if ag.is_dir():
        for path in sorted(ag.glob('*.md')):
            head = read_frontmatter(path)
            agents.append({'name': path.stem,
                           'description': head.get('description', '')})
    cm = source / 'commands'
    if cm.is_dir():
        for path in sorted(cm.rglob('*.md')):
            head = read_frontmatter(path)
            commands.append({'name': path.stem,
                             'description': head.get('description', '')})
    return skills, agents, commands


def read_frontmatter(path: Path) -> dict:
    """Read the small YAML-ish frontmatter without a YAML dependency."""
    try:
        text = path.read_text(encoding='utf-8', errors='replace')
    except OSError:
        return {}
    if not text.startswith('---'):
        return {}
    parts = text.split('---', 2)
    if len(parts) < 3:
        return {}
    data = {}
    for line in parts[1].splitlines():
        if ':' not in line:
            continue
        key, _, value = line.partition(':')
        key = key.strip().lower()
        value = value.strip().strip('"\'')
        if key in ('name', 'description'):
            data[key] = value
    return data


def collect_plans(source: Path):
    out = []
    plans = source / 'plans'
    if not plans.is_dir():
        return out
    for path in sorted(plans.glob('*.md')):
        try:
            mtime = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
        except OSError:
            continue
        out.append({'name': path.stem, 'day': mtime})
    return out


# --------------------------------------------------------------------------
# Avello / Anthropic enrichment
# --------------------------------------------------------------------------

class Enricher:
    """Summarize real session content through the Anthropic Messages API.

    The gateway is Anthropic-compatible: POST {base}/v1/messages with
    x-api-key. Answers are cached on disk by content hash so re-runs do not
    re-bill the same prompt.
    """

    SYSTEM = ('You label Claude Fable 5.2 Code sessions for a local dashboard. '
              'Answer with a single JSON object and nothing else: '
              '{"title": string, "summary": string, "tags": [string]}. '
              'title: max 60 characters, no path prefixes. '
              'summary: max 200 characters, factual, no secrets. '
              'tags: up to 5 short lowercase keywords.')

    def __init__(self, model: str, cache_dir: Path, timeout: int, retries: int):
        self.base = os.environ.get('ANTHROPIC_BASE_URL', 'https://avellogateway.online').rstrip('/')
        self.token = os.environ.get('ANTHROPIC_AUTH_TOKEN', '')
        self.model = model
        self.cache_dir = cache_dir
        self.timeout = timeout
        self.retries = retries
        self.stats = Counter()
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def available(self) -> bool:
        return bool(self.token)

    def _key(self, payload: str) -> Path:
        digest = hashlib.sha256(
            f'{self.model}|{self.SYSTEM}|{payload}'.encode('utf-8')).hexdigest()[:32]
        return self.cache_dir / f'{digest}.json'

    def summarize(self, text: str):
        if not text or not self.available():
            return None
        safe = scrub(text)[:4000]
        if not safe.strip():
            return None
        key = self._key(safe)
        if key.is_file():
            try:
                cached = json.loads(key.read_text(encoding='utf-8'))
                self.stats['cache'] += 1
                return cached
            except (OSError, ValueError):
                pass
        result = self._call(safe)
        if result is None:
            self.stats['failed'] += 1
            return None
        try:
            key.write_text(json.dumps(result, ensure_ascii=False), encoding='utf-8')
        except OSError:
            pass
        self.stats['enriched'] += 1
        return result

    def _call(self, text: str):
        body = json.dumps({
            'model': self.model,
            'max_tokens': 400,
            'system': self.SYSTEM,
            'messages': [{'role': 'user', 'content': text}],
        }).encode('utf-8')
        headers = {
            'content-type': 'application/json',
            'anthropic-version': '2023-06-01',
            'x-api-key': self.token,
            'authorization': 'Bearer ' + self.token,
        }
        for attempt in range(self.retries + 1):
            request = urllib.request.Request(self.base + '/v1/messages', data=body,
                                             method='POST', headers=headers)
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    payload = json.loads(response.read().decode('utf-8', 'replace'))
            except urllib.error.HTTPError as error:
                if error.code in (429, 500, 502, 503, 504) and attempt < self.retries:
                    time.sleep(min(2 ** attempt, 20))
                    continue
                return None
            except (urllib.error.URLError, TimeoutError, ValueError):
                if attempt < self.retries:
                    time.sleep(min(2 ** attempt, 20))
                    continue
                return None
            content = payload.get('content')
            if not isinstance(content, list) or not content:
                return None
            block = content[0]
            if not isinstance(block, dict) or block.get('type') != 'text':
                return None
            match = re.search(r'\{.*\}', block.get('text', ''), re.S)
            if not match:
                return None
            try:
                parsed = json.loads(match.group(0))
            except ValueError:
                return None
            if not isinstance(parsed, dict):
                return None
            return {
                'title': short(str(parsed.get('title', '')), 60),
                'summary': short(str(parsed.get('summary', '')), 200),
                'tags': [short(str(t), 24).lower() for t in (parsed.get('tags') or [])][:5],
            }


# --------------------------------------------------------------------------
# Graph construction
# --------------------------------------------------------------------------

def build_graph(source: Path, zone: ZoneInfo, enricher, limit, max_sessions, max_bytes):
    sessions = collect_sessions(source, max_sessions, max_bytes)
    skills, agents, commands = collect_catalog(source)
    memory_files = collect_memory_files(source)
    plans = collect_plans(source)

    nodes = []
    links = []
    node_ids = set()

    def add(node):
        if node['id'] in node_ids:
            return None
        node_ids.add(node['id'])
        nodes.append(node)
        return node

    # One area per Claude Fable 5.2 Code project with real activity.
    labels = []
    for session in sessions:
        label = project_label(session.project_dir)
        if is_ephemeral_area(label):
            label = 'Sessions'
        if label not in labels:
            labels.append(label)
    for project_dir, _ in memory_files:
        label = project_label(project_dir)
        if is_ephemeral_area(label):
            label = 'Sessions'
        if label not in labels:
            labels.append(label)

    areas = []
    for label in labels:
        key = area_key(label)
        if key in areas:
            continue
        areas.append(key)
        add({'id': f'area:{key}', 'label': label.upper(), 'kind': 'area',
             'layer': 'core', 'area': key, 'path': '',
             'note': 'Claude Fable 5.2 Code project', 'deg': 0})
        links.append({'s': 'root', 't': f'area:{key}', 'k': 'tree'})

    add({'id': 'root', 'label': 'Claude Fable 5.2 Code', 'kind': 'root', 'layer': 'core',
         'area': None, 'path': '', 'note': 'Real activity from this machine', 'deg': 0})

    # Sessions grouped per project: the project is the routine, the session the run.
    by_project = {}
    for session in sessions:
        by_project.setdefault(area_for(project_label(session.project_dir)), []).append(session)

    enriched = 0
    for label, group in by_project.items():
        area = area_key(label)
        if area not in areas:
            continue
        routine_id = f'routine:{safe_name(label.lower())}'
        group = sorted(group, key=lambda s: (s.ended or s.started or
                                             datetime.min.replace(tzinfo=timezone.utc)),
                       reverse=True)
        last = group[0]
        last_stamp = last.ended or last.started
        cost_30d = round(sum(s.cost for s in group
                              if (s.ended or s.started)
                              and (s.ended or s.started) >= datetime.now(timezone.utc) - timedelta(days=30)), 4)
        add({'id': routine_id, 'label': safe_name(label.lower()), 'kind': 'routine',
             'layer': 'routines', 'area': area, 'path': '',
             'note': f'{len(group)} Claude Fable 5.2 Code session(s)',
             'model': last.model, 'runs_n': len(group), 'last_status': 'ok',
             'last_ts': last_stamp.isoformat().replace('+00:00', 'Z') if last_stamp else '',
             'cost_30d': cost_30d, 'deg': 0})
        links.append({'s': f'area:{area}', 't': routine_id, 'k': 'routine'})

        for session in group:
            stamp = session.ended or session.started
            day = stamp.astimezone(zone).date().isoformat() if stamp else None
            title = session.title or short(session.prompts[0], 60) if session.prompts else session.title
            title = title or f'Session {session.sid[:8]}'
            note = ''
            if enricher and enriched < limit and session.prompts:
                summary = enricher.summarize('\n'.join(session.prompts[:6]))
                if summary:
                    title = summary['title'] or title
                    note = summary['summary']
                    enriched += 1
            if not note:
                first = next((p for p in session.prompts if len(p) > 12), '')
                note = short(first, 180)
            run_id = f'run:{safe_name(session.sid)}'
            add({'id': run_id, 'label': short(title, 60), 'kind': 'run', 'layer': 'runs',
                 'area': area, 'path': '',
                 'note': note or 'Claude Fable 5.2 Code session',
                 'ts': stamp.isoformat().replace('+00:00', 'Z') if stamp else '',
                 'day': day, 'model': session.model, 'status': 'ok',
                 'cost': round(session.cost, 4), 'secs': session.duration, 'deg': 0})
            links.append({'s': routine_id, 't': run_id, 'k': 'run'})

            for index, prompt in enumerate(session.prompts[:4]):
                prompt_id = f'note:{safe_name(session.sid)}:{index}'
                add({'id': prompt_id, 'label': short(prompt, 60) or 'Prompt',
                     'kind': 'note', 'layer': 'memory', 'area': area, 'path': '',
                     'note': short(prompt, 180), 'day': day, 'deg': 0})
                links.append({'s': run_id, 't': prompt_id, 'k': 'reference'})

    # Skills, agents and commands as catalogue nodes.
    for entry in skills:
        skill_id = f'skill:{safe_name(entry["name"])}'
        add({'id': skill_id, 'label': entry['name'], 'kind': 'skill', 'layer': 'skills',
             'area': None, 'path': '', 'note': short(entry.get('description', ''), 160),
             'deg': 0})
        links.append({'s': 'root', 't': skill_id, 'k': 'skill'})
    for entry in agents:
        agent_id = f'app:{safe_name(entry["name"])}'
        add({'id': agent_id, 'label': entry['name'], 'kind': 'app', 'layer': 'apps',
             'area': None, 'path': '', 'note': short(entry.get('description', ''), 160),
             'deg': 0})
        links.append({'s': 'root', 't': agent_id, 'k': 'app'})
    for entry in commands:
        command_id = f'host:{safe_name(entry["name"])}'
        add({'id': command_id, 'label': entry['name'], 'kind': 'host', 'layer': 'apps',
             'area': None, 'path': '', 'note': short(entry.get('description', ''), 160),
             'deg': 0})
        links.append({'s': 'root', 't': command_id, 'k': 'app'})

    # Project memory files.
    for project_dir, path in memory_files:
        area = area_for(project_label(project_dir))
        if area not in areas:
            continue
        memory_id = f'memory:{safe_name(project_dir)}:{safe_name(path.stem)}'
        try:
            mtime = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
        except OSError:
            continue
        add({'id': memory_id, 'label': path.stem.replace('-', ' ').replace('_', ' ').title(),
             'kind': 'memory', 'layer': 'memory', 'area': area, 'path': '',
             'note': 'Project memory file',
             'day': mtime.astimezone(zone).date().isoformat(), 'deg': 0})
        links.append({'s': f'area:{area}', 't': memory_id, 'k': 'file'})

    # Plans.
    for entry in plans:
        area = areas[0] if areas else 'workspace'
        plan_id = f'plan:{safe_name(entry["name"])}'
        add({'id': plan_id, 'label': entry['name'].replace('-', ' ').title(),
             'kind': 'plan', 'layer': 'memory', 'area': area, 'path': '',
             'note': 'Claude Fable 5.2 Code plan',
             'day': entry['day'].astimezone(zone).date().isoformat(), 'deg': 0})
        links.append({'s': f'area:{area}', 't': plan_id, 'k': 'file'})

    degree = Counter()
    for edge in links:
        degree[edge['s']] += 1
        degree[edge['t']] += 1
    for node in nodes:
        node['deg'] = degree.get(node['id'], 0)

    brain = {
        'generated': datetime.now(timezone.utc).isoformat(),
        'areas': areas,
        'counts': {kind: sum(1 for n in nodes if n['kind'] == kind) for kind in KINDS},
        'layers': {layer: sum(1 for n in nodes if n['layer'] == layer) for layer in LAYERS},
        'nodes': nodes[:MAX_NODES],
        'links': links[:MAX_LINKS],
    }
    return brain, sessions

def build_routines(brain, zone: ZoneInfo):
    """Routine rows for the "Today's routines" panel, from real sessions."""
    now = datetime.now(zone)
    today = now.date().isoformat()
    yesterday = (now - timedelta(days=1)).date().isoformat()
    runs = [n for n in brain['nodes'] if n['kind'] == 'run']
    routines = []
    feed = []
    for node in sorted(brain['nodes'], key=lambda n: n.get('label', '')):
        if node['kind'] != 'routine':
            continue
        project_runs = [r for r in runs if r['id'].startswith('run:')
                        and r.get('area') == node.get('area')]
        project_runs.sort(key=lambda r: r.get('ts') or '', reverse=True)
        fired = [r for r in project_runs if r.get('day') == today]
        last = project_runs[0] if project_runs else None
        routines.append({
            'name': node.get('label', ''),
            'enabled': True,
            'manual_trigger': True,
            'state': 'idle',
            'host': 'local',
            'model': node.get('model') or 'claude-fable-5-2',
            'effort': '',
            'manual': True,
            'fired_today': bool(fired),
            'next_fire': None,
            'last': ({
                'status': last.get('status', 'ok'),
                'cost': last.get('cost', 0),
                'head': last.get('label', ''),
                'ts': last.get('ts', ''),
                'secs': last.get('secs', 0),
            } if last else None),
        })
        for run in project_runs[:1]:
            feed.append({
                'name': node.get('label', ''),
                'status': run.get('status', 'ok'),
                'head': run.get('label', ''),
                'kind': 'session',
                'ts': run.get('ts', ''),
                'secs': run.get('secs', 0),
                'cost': run.get('cost', 0),
            })
    feed.sort(key=lambda f: f.get('ts') or '', reverse=True)

    def window(day):
        selected = [r for r in runs if r.get('day') == day]
        return {'error': 0, 'ok': len(selected),
                'cost': round(sum(r.get('cost') or 0 for r in selected), 4)}

    return {
        'routines': routines,
        'feed': feed[:40],
        'today': window(today),
        'yesterday': window(yesterday),
        'registry_error': None,
    }


def build_panels(brain, zone: ZoneInfo):
    now = datetime.now(zone)
    today = now.date().isoformat()
    week_from = (now - timedelta(days=now.weekday())).date().isoformat()

    runs = [n for n in brain['nodes'] if n['kind'] == 'run']
    by_day = Counter(r['day'] for r in runs if r.get('day'))
    notes = sum(1 for n in brain['nodes'] if n['kind'] == 'note')
    skills = sum(1 for n in brain['nodes'] if n['kind'] == 'skill')
    total_cost = round(sum(r.get('cost') or 0 for r in runs), 4)
    last_run = max(runs, key=lambda r: r.get('ts') or '') if runs else None
    week_sessions = sum(1 for r in runs if (r.get('day') or '') >= week_from)

    days = []
    by_day_runs = defaultdict(list)
    for run in runs:
        if run.get('day'):
            by_day_runs[run['day']].append(run)
    for offset in range(13, -1, -1):
        day = (now - timedelta(days=offset)).date().isoformat()
        day_runs = sorted(by_day_runs.get(day, []), key=lambda r: r.get('ts') or '')
        if day_runs:
            items = [{'kind': 'plan', 'text': r['label']} for r in day_runs[:4]]
            if len(day_runs) > 4:
                items.append({'kind': 'plan',
                              'text': f'{len(day_runs) - 4} more session(s)'})
        else:
            items = [{'kind': 'plan', 'text': 'No sessions recorded'}]
        days.append({'date': day, 'items': items})

    lanes = dict(Counter(r.get('area') or 'other' for r in runs).most_common(8))

    return {
        'rendered': datetime.now(timezone.utc).isoformat(),
        'today': {
            'date': today,
            'plan': ([{'kind': 'plan', 'text': last_run['label']}] if last_run else []),
            'tracker': [],
        },
        'pulse': {
            'week_from': week_from,
            'quotas': {
                'sessions': [week_sessions, None],
                'projects': [len(brain['areas']), None],
            },
            'counters': {
                'sessions': len(runs),
                'notes': notes,
                'skills': skills,
                'cost_usd': total_cost,
            },
            'quotas_line': 'Real activity from this machine',
            'last_row': {
                'date': last_run.get('day') if last_run else today,
                'note': last_run['label'] if last_run else 'No sessions recorded yet',
            },
        },
        'actions': {
            'overdue': [],
            'due': [],
            'count_overdue': 0,
            'count_due': 0,
            'lanes': lanes,
        },
        'plans': {
            'from': (now - timedelta(days=13)).date().isoformat(),
            'to': today,
            'days': days,
        },
        'mail': {'mail': 'not connected', 'calendar': 'not connected',
                 'scanned': '', 'status': 'none'},
    }


def build_config(brain, zone: ZoneInfo):
    now = datetime.now(zone)
    runs = [n for n in brain['nodes'] if n['kind'] == 'run']
    notes = sum(1 for n in brain['nodes'] if n['kind'] == 'note')
    skills = sum(1 for n in brain['nodes'] if n['kind'] == 'skill')
    memories = sum(1 for n in brain['nodes'] if n['kind'] == 'memory')
    plans = sum(1 for n in brain['nodes'] if n['kind'] == 'plan')
    last_run = max(runs, key=lambda r: r.get('ts') or '') if runs else None

    config = json.loads((BASE / 'data' / 'sample' / 'config.json').read_text(encoding='utf-8'))
    config['gate_start'] = (now - timedelta(days=90)).date().isoformat()
    config['gate_end'] = now.date().isoformat()
    config['review'] = (now + timedelta(days=14)).date().isoformat()
    config['target'] = 'Claude Fable 5.2 Code activity'
    config['clocks'] = [['Local', str(zone)], ['London', 'Europe/London']]
    config['local_tz'] = str(zone)

    # The focus strip must read like a real desk: what is on top right now,
    # what to pick up next, and how much is already indexed.
    if last_run:
        start_day = last_run.get('day') or now.date().isoformat()
        project = (last_run.get('area') or 'sessions').replace('-', ' ').title()
        primary = last_run['label']
        summary = last_run.get('note') or f'Session in {project}.'
        duration_minutes = round((last_run.get('secs') or 0) / 60)
        duration = f'{duration_minutes} min' if duration_minutes else ''
        secondary = f'Resume {project}: {short(summary, 90)}'
        next_label = f'Continue in {project}'
        next_step = f'Open {project} in the graph and continue the last session.'
    else:
        start_day = now.date().isoformat()
        primary = 'Claude Fable 5.2 Code'
        summary = 'No session recorded yet.'
        duration = ''
        secondary = 'Run a session, then rebuild the dashboard.'
        next_label = 'Start a session'
        next_step = 'Run ./refresh_real_data.sh after your next session.'

    completed = [f'{len(runs)} sessions indexed']
    if brain['areas']:
        completed.append(f'{len(brain["areas"])} project areas mapped')
    if skills:
        completed.append(f'{skills} skills catalogued')
    if memories:
        completed.append(f'{memories} memory files linked')

    focus = config.setdefault('focus', {})
    focus.update({
        'updated': now.date().isoformat(),
        'start': start_day,
        'primary': primary,
        'secondary': secondary,
        'next_label': next_label,
        'summary': summary,
        'next': next_step,
        'waiting': 'Nothing is blocked.',
        'note': 'Live snapshot of local Claude Fable 5.2 Code activity.',
        'progress_label': f'{len(runs)} sessions · {len(brain["areas"])} projects',
        'progress_detail': (f'{notes} prompts, {skills} skills, {plans} plans, '
                            f'{memories} memory files.'),
        'prep_heading': 'Latest session',
        'wait_heading': 'Nothing blocking',
        'duration': duration,
        'views': 'Real Claude Fable 5.2 Code data',
        'completed': completed,
    })
    return config


# --------------------------------------------------------------------------

# --------------------------------------------------------------------------
# MAPS memory map (Card 1 of the free MAPS guide)
#
# A short root map (under 60 lines) that holds no facts, only one line per
# area pointing at a signpost. Each signpost (under 80 lines) carries the six
# fixed sections in order and points at the real documents. Every fact has
# exactly one home. The checker (check_memory_map.py) confirms every listed
# path still exists and every signpost has the six sections in order.
# --------------------------------------------------------------------------

MAP_SECTIONS = ['Projects', 'State', 'Skills', 'Memory', 'Routines', 'Not here']


def build_memory_map(source: Path, areas, sessions, memory_files, catalog, out: Path):
    """Write the MAPS root map and one signpost per area."""
    out.mkdir(parents=True, exist_ok=True)
    areas_dir = out / 'areas'
    areas_dir.mkdir(parents=True, exist_ok=True)

    by_area = {}
    for session in sessions:
        by_area.setdefault(area_for(project_label(session.project_dir)), []).append(session)
    memory_by_area = {}
    for project_dir, path in memory_files:
        memory_by_area.setdefault(area_for(project_label(project_dir)), []).append(path)

    skills, agents, commands = catalog
    signposts = {}
    for area in areas:
        label = area.replace('-', ' ').title()
        group = by_area.get(area, [])
        lines = [f'# {label}', '']
        # Projects
        lines.append('## Projects')
        for session in group[:8]:
            title = session.title or short(session.prompts[0], 50) if session.prompts else session.sid[:8]
            lines.append(f'- [{short(title, 60)}]({session.path}):')
        if not group:
            lines.append('- (no sessions recorded)')
        lines.append('')
        # State
        lines.append('## State')
        if group:
            last = max(group, key=lambda s: s.ended or s.started or datetime.min.replace(tzinfo=timezone.utc))
            stamp = last.ended or last.started
            lines.append(f'- Last session: {stamp.astimezone(ZoneInfo("America/Maceio")).date().isoformat() if stamp else "unknown"}')
            lines.append(f'- Sessions recorded: {len(group)}')
        else:
            lines.append('- No state recorded yet.')
        lines.append('')
        # Skills
        lines.append('## Skills')
        for entry in skills[:6]:
            lines.append(f'- [{entry["name"]}]({source / "skills" / entry["name"] / "SKILL.md"}):')
        if not skills:
            lines.append('- (none installed)')
        lines.append('')
        # Memory
        lines.append('## Memory')
        for path in memory_by_area.get(area, [])[:10]:
            lines.append(f'- [{path.stem}]({path}):')
        if not memory_by_area.get(area):
            lines.append('- (no memory files)')
        lines.append('')
        # Routines
        lines.append('## Routines')
        if group:
            lines.append(f'- Sessions are the record of work in this area.')
        else:
            lines.append('- (none)')
        lines.append('')
        # Not here
        lines.append('## Not here')
        lines.append('- Generated from local Claude Fable 5.2 Code activity.')

        text = '\n'.join(lines).rstrip() + '\n'
        # Keep the signpost under 80 lines, as the guide requires.
        if text.count('\n') > 79:
            text = '\n'.join(text.split('\n')[:79]).rstrip() + '\n'
        target = areas_dir / f'{area}.md'
        target.write_text(text, encoding='utf-8')
        signposts[area] = target

    # Root map: one line per area, no facts.
    root_lines = ['# Memory map', '', 'One signpost per area. Each fact has one home.', '']
    for area in areas:
        label = area.replace('-', ' ').title()
        root_lines.append(f'- [{label}](areas/{area}.md):')
    if len(root_lines) > 59:
        root_lines = root_lines[:59]
    root = out / 'index.md'
    root.write_text('\n'.join(root_lines).rstrip() + '\n', encoding='utf-8')
    return root, signposts


def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + '\n',
                         encoding='utf-8')
    temporary.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Build AI OS dashboard data from real Claude Fable 5.2 Code activity.')
    parser.add_argument('--source', type=Path, default=Path.home() / '.claude',
                        help='Claude Fable 5.2 Code home folder (default ~/.claude)')
    parser.add_argument('--mode', choices=['sample', 'user'], default='sample',
                        help='Where to write: data/sample (full UI) or data/user (imported)')
    parser.add_argument('--tz', default=os.environ.get('AI_OS_TZ', 'America/Maceio'),
                        help='IANA timezone for local days and clock (default America/Maceio)')
    parser.add_argument('--out', type=Path, default=None, help='Output directory override')
    parser.add_argument('--cache-dir', type=Path, default=None,
                        help='Enrichment cache directory (default ~/.cache/ai-os-dashboard)')
    parser.add_argument('--memory-map', type=Path, default=None,
                        help='Where to write the MAPS memory map (default <out>/maps)')
    parser.add_argument('--enrich', action='store_true',
                        help='Summarize sessions through the Anthropic Messages API')
    parser.add_argument('--model', default='claude-sonnet-5', help='Model used for enrichment')
    parser.add_argument('--limit', type=int, default=40,
                        help='Maximum sessions enriched per run')
    parser.add_argument('--max-sessions', type=int, default=400,
                        help='Maximum sessions read from the transcript store')
    parser.add_argument('--max-bytes', type=int, default=20 * 1024 * 1024,
                        help='Skip transcripts larger than this')
    parser.add_argument('--timeout', type=int, default=90, help='Per-request timeout (seconds)')
    parser.add_argument('--retries', type=int, default=2, help='Retries per request')
    args = parser.parse_args()

    source = args.source.expanduser().resolve()
    if not source.is_dir():
        parser.error(f'--source must name an existing folder: {source}')
    try:
        zone = ZoneInfo(args.tz)
    except Exception:
        parser.error(f'--tz must be an IANA zone name: {args.tz}')

    out = args.out.expanduser() if args.out else BASE / 'data' / args.mode
    out = out.resolve()

    enricher = None
    if args.enrich:
        # The cache lives outside the package: any new file inside the package
        # folder would break the SHA256SUMS verification in setup.py.
        cache_dir = args.cache_dir.expanduser() if args.cache_dir else \
            Path.home() / '.cache' / 'ai-os-dashboard' / 'enrichment'
        enricher = Enricher(args.model, cache_dir, args.timeout, args.retries)
        if not enricher.available():
            print('Enrichment skipped: ANTHROPIC_AUTH_TOKEN is not set.', file=sys.stderr)

    brain, sessions = build_graph(source, zone, enricher, args.limit,
                                  args.max_sessions, args.max_bytes)
    catalog = collect_catalog(source)
    memory_files = collect_memory_files(source)
    runs_data = build_routines(brain, zone)
    # Routines ride inside brain.json: the server reads them from there, so the
    # package folder keeps exactly the three files the front-end expects.
    brain['runs'] = runs_data
    panels = build_panels(brain, zone)
    config = build_config(brain, zone)

    write_json(out / 'brain.json', brain)
    write_json(out / 'panels.json', panels)
    write_json(out / 'config.json', config)

    map_dir = args.memory_map.expanduser() if args.memory_map else out / 'maps'
    root_map, signposts = build_memory_map(source, brain['areas'], sessions,
                                           memory_files, catalog, map_dir.resolve())
    print(f'Memory map    : {root_map} ({len(signposts)} signposts)')

    print(f'Sessions read : {len(sessions)}')
    print(f'Nodes written : {len(brain["nodes"])}  links: {len(brain["links"])}')
    print(f'Areas         : {len(brain["areas"])}')
    print(f'Routines      : {len(runs_data["routines"])}')
    print(f'Output        : {out}')
    if enricher:
        print(f'Enrichment    : {dict(enricher.stats)}')


if __name__ == '__main__':
    main()

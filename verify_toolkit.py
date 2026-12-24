"""Auditoria local somente leitura. Nao importa nem executa codigo dos repositorios."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
GROUPS = ('tools', 'ui-libraries', 'blender', 'visual-assets')

def run(args):
    p = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30)
    return {'exit_code': p.returncode, 'stdout': p.stdout.strip(), 'stderr': p.stderr.strip()}

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def audit():
    result = {'root': str(ROOT), 'reports': {}, 'checkouts': [], 'studio_plugins': []}
    for group in GROUPS:
        report = ROOT / group / 'report.json'
        try:
            result['reports'][group] = {'present': True, 'data': json.loads(report.read_text(encoding='utf-8-sig'))}
        except (OSError, ValueError) as exc:
            result['reports'][group] = {'present': False, 'error': str(exc)}
        base = ROOT / group
        if not base.exists():
            continue
        candidates = list(base.glob('*/.git')) + list(base.glob('*/*/.git'))
        for marker in candidates:
            repo = marker.parent
            result['checkouts'].append({'path': str(repo), 'commit': run(['git', '-C', str(repo), 'rev-parse', 'HEAD']), 'origin': run(['git', '-C', str(repo), 'remote', 'get-url', 'origin']), 'status': run(['git', '-C', str(repo), 'status', '--short'])})
    plugin_dir = Path.home() / 'AppData/Local/Roblox/Plugins'
    if plugin_dir.exists():
        for p in plugin_dir.iterdir():
            if p.is_file() and p.suffix.lower() in ('.rbxm', '.rbxmx', '.lua', '.luau'):
                result['studio_plugins'].append({'path': str(p), 'bytes': p.stat().st_size, 'sha256': digest(p)})
    result['audits'] = []
    for report in sorted((ROOT / 'audits').glob('*/report.json')):
        result['audits'].append({'path': str(report), 'sha256': digest(report), 'bytes': report.stat().st_size})
    runtime = ROOT / 'studio-runtime-report.json'
    if runtime.exists():
        result['studio_runtime'] = json.loads(runtime.read_text(encoding='utf-8'))
    baseline = ROOT / 'existing-project-baseline.json'
    if baseline.exists():
        project = ROOT / 'project'
        original = json.loads(baseline.read_text(encoding='utf-8'))
        changed = [name for name, expected in original.items() if not (project / name).is_file() or digest(project / name) != expected]
        result['existing_project_check'] = {'baseline_files': len(original), 'changed_or_missing': changed, 'unchanged': not changed, 'scope': 'Only files in recorded baseline; not an exhaustive pre-session snapshot.'}
    return result

if __name__ == '__main__':
    result = audit()
    output = ROOT / 'verification.json'
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'report': str(output), 'reports_present': {k: v['present'] for k, v in result['reports'].items()}, 'checkouts': len(result['checkouts']), 'studio_plugins': result['studio_plugins']}, ensure_ascii=False, indent=2))
    sys.exit(0 if all(r['present'] for r in result['reports'].values()) else 1)

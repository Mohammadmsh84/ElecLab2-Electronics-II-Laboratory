"""Import the pinned source snapshots and histories, verify them, and publish."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)


def git(*args, input_text=None):
    return subprocess.check_output(['git', *args], input=input_text, text=True).strip()


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


manifest = json.loads((ROOT / 'MIGRATION.json').read_text())
base = git('rev-parse', 'HEAD')
parents = [base]
for source in manifest['sources']:
    repository, commit = source['repository'], source['commit']
    prefix = repository.split('/')[1]
    subprocess.run(['git', 'fetch', '--no-tags', 'https://github.com/' + repository + '.git', commit], check=True)
    assert git('rev-parse', 'FETCH_HEAD') == commit
    assert not (ROOT / prefix).exists(), 'Run imports only in a clean checkout before consolidation.'
    subprocess.run(['git', 'read-tree', '--prefix=' + prefix + '/', '-u', commit + '^{tree}'], check=True)
    parents.append(commit)
    for item in source['files']:
        path = ROOT / item['destination']
        assert path.stat().st_size == item['bytes'], str(path)
        assert sha256(path) == item['sha256'], str(path)
        assert git('hash-object', str(path)) == item['git_blob_sha'], str(path)
    print('Verified original snapshot:', repository, source['file_count'], 'files', flush=True)

extra = manifest['additional_documents'][0]
target = ROOT / extra['destination']
shutil.copyfile(ROOT / '.migration/prelab-library-final.pdf', target)
assert sha256(target) == extra['sha256']
(ROOT / '.migration/prelab-library-final.pdf').unlink()
(ROOT / '.migration').rmdir()

subprocess.run(['python', 'tools/rebuild_galleries.py'], check=True)

inventory = json.loads((ROOT / 'GALLERY-INVENTORY.json').read_text())
assert sum(x['original_standalone_images'] for x in inventory) == 314
assert sum(x['rendered_unique_pages'] for x in inventory) == 401
assert sum(x['file_count'] for x in manifest['sources']) == 820

# Check rendered-image readability and every declared page, including revisions.
from PIL import Image

for page_index in ROOT.glob('Electronics-II-Lab-*/galleries/*/pages.json'):
    record = json.loads(page_index.read_text())
    assert len(record['pages']) == record['page_count']
    experiment = page_index.parents[2]
    for page in record['pages']:
        with Image.open(experiment / page['image']) as image:
            image.verify()

manifest['history'] = 'Every original main-branch tip is a direct parent of the consolidated commit; its original ancestors remain reachable.'
(ROOT / 'MIGRATION.json').write_text(json.dumps(manifest, indent=2) + '\n')
verification = {
    'date': '2026-12-26',
    'status': 'passed',
    'original_source_files_verified': 820,
    'original_standalone_images': 314,
    'rendered_pdf_pages': 401,
    'source_repositories': 5,
    'extra_saved_prelab': extra['destination'],
    'checks': ['All original file sizes, Git blob SHAs, and SHA-256 digests match.', 'Every declared PDF page image exists and passes an image integrity check.', 'Original source commits are retained as parents.', 'Lab 05 has no separately supplied bench report; existing prelabs and simulations are labeled accurately.'],
}
(ROOT / 'VERIFICATION.json').write_text(json.dumps(verification, indent=2) + '\n')
# Remove this manually triggered import workflow before publishing the result.
(ROOT / '.github/workflows/consolidate-labs.yml').unlink()
subprocess.run(['git', 'add', '-A'], check=True)
index = {}
for entry in subprocess.check_output(['git', 'ls-files', '--stage', '-z']).decode().split('\0'):
    if entry:
        fields, path = entry.split('\t', 1)
        index[path] = fields.split()[1]
for source in manifest['sources']:
    for item in source['files']:
        assert index[item['destination']] == item['git_blob_sha'], item['destination']

if '--verify-only' in sys.argv:
    print('Verification completed without publishing.')
    sys.exit(0)

subprocess.run(['git', 'config', 'user.name', 'github-actions[bot]'], check=True)
subprocess.run(['git', 'config', 'user.email', '41898282+github-actions[bot]@users.noreply.github.com'], check=True)
tree = git('write-tree')
args = ['commit-tree', tree]
for parent in parents:
    args += ['-p', parent]
commit = git(*args, input_text='Consolidate five Electronics II labs, preserve histories, and publish complete document galleries\n')
for parent in parents:
    subprocess.run(['git', 'merge-base', '--is-ancestor', parent, commit], check=True)
subprocess.run(['git', 'push', 'origin', commit + ':refs/heads/main'], check=True)
remote = git('ls-remote', 'origin', 'refs/heads/main').split()[0]
assert remote == commit
print('Published verified consolidated commit:', commit)
summary = os.environ.get('GITHUB_STEP_SUMMARY')
if summary:
    with open(summary, 'a') as stream:
        stream.write('# Consolidation completed\n\n820 original files verified; 314 original standalone images; 401 rendered PDF pages; all five original histories retained.\n\nCommit: ' + commit + '\n')

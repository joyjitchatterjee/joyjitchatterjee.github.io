"""Preserve independently audited full-text links across CV updates."""
import json
from pathlib import Path
from validate import profile_record, web_url

ROOT = Path(__file__).resolve().parents[1]
def load_access(profile):
    records = json.loads((ROOT/'content/publication-access.json').read_text())
    sources = {x['id']: x for x in json.loads((ROOT/'content/sources.json').read_text())}
    seen = set()
    urls = set()
    for item in records:
        title = item['publication_title']
        profile_record(profile, {'section':'publications', 'title':title})
        web_url(item['url'])
        label = item['label']
        if not isinstance(label, str) or not label.strip() or '—' in label:
            raise ValueError('Invalid publication access record')
        key = (title, label)
        destination = (title, item['url'])
        if key in seen or destination in urls or item['source'] not in sources:
            raise ValueError('Invalid publication access record')
        # Explicit version links have individual audited sources; the generic
        # full-text records may instead cite a broader publication audit.
        if label != 'Open full text' and sources[item['source']].get('url') != item['url']:
            raise ValueError('Publication version link must match its audited source')
        seen.add(key)
        urls.add(destination)
    return records

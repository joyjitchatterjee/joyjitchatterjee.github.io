"""Multiple verified publication versions must not duplicate publication records."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from build import pubs
from publication_access import load_access


class PublicationVersionTests(unittest.TestCase):
    def test_glow_versions_preserve_one_record_and_original_download(self):
        title = 'Graph-Grounded Multimodal Agent for Trustworthy Power-Line Operations and Maintenance'
        profile = json.loads((ROOT/'content/profile.json').read_text())
        downloads = json.loads((ROOT/'content/downloads.json').read_text())
        items = [item for item in profile['publications'] if item['title'] == title]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['date'], 'Oct 2026')
        rendered = pubs(items, downloads, load_access(profile))
        self.assertEqual(rendered.count('<article class="publication"'), 1)
        for url in (
            'assets/papers/glow-2026-power-line-om.pdf',
            'https://glow-workshop.github.io/iswc2026/',
            'https://ceur-ws.org/Vol-4313/glow-paper6.pdf',
            'https://arxiv.org/abs/2612.11766',
        ):
            self.assertIn(f'href="{url}"', rendered)
        self.assertIn('Published proceedings (CEUR Vol. 4313, 2026)', rendered)
        self.assertIn('arXiv:2612.11766', rendered)
        original = next(item for item in downloads if item['publication_title'] == title)
        self.assertEqual(original['source_url'], 'https://temp-iswc26-workshops.netlify.app/glow-paper6.pdf')
        self.assertEqual(original['sha256'], '9ffaa18f2793d791f3cc866eafa6c2aaac04a1fa426b120f49b5938133dc4d6f')

    def test_generic_fulltext_does_not_duplicate_local_pdf(self):
        profile = json.loads((ROOT/'content/profile.json').read_text())
        downloads = json.loads((ROOT/'content/downloads.json').read_text())
        access = load_access(profile)
        download_titles = {item['publication_title'] for item in downloads}
        generic = next(item for item in access if item['label'] == 'Open full text'
                       and item['publication_title'] in download_titles)
        items = [item for item in profile['publications'] if item['title'] == generic['publication_title']]
        rendered = pubs(items, downloads, access)
        self.assertNotIn('Open full text ↗', rendered)

import copy
import datetime as dt
import importlib
import html
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate import profile_record,validate_profile,validate_media,validate_showcase,validate_downloads
from refresh_cv import extract,removals,compare
from build import e

def enterprise_case_record(profile):
    cases=json.loads((ROOT/'content/showcase.json').read_text())['cases']
    case=next(item for item in cases if item['id']=='enterprise-ai')
    return profile_record(profile,case['record'])

class ContentTests(unittest.TestCase):
    def setUp(self):self.profile=json.loads((ROOT/'content/profile.json').read_text())
    def test_valid_current_content(self):
        validate_profile(self.profile);validate_media(json.loads((ROOT/'content/media.json').read_text()))
    def test_unsafe_publication_link_rejected(self):
        self.profile['publications'][0]['url']='javascript:alert(1)'
        with self.assertRaises(ValueError):validate_profile(self.profile)
    def test_duplicate_record_rejected(self):
        self.profile['talks'].append(self.profile['talks'][0])
        with self.assertRaises(ValueError):validate_profile(self.profile)
    def test_future_event_not_completed(self):
        self.profile['talks'][0].update(date='10 Nov 2099',status='completed')
        with self.assertRaises(ValueError):validate_profile(self.profile)
    def test_past_announcement_is_not_upcoming(self):
        self.profile['talks'][0].update(date='10 Nov 2000',status='upcoming')
        with self.assertRaises(ValueError):validate_profile(self.profile)
    def test_unknown_evidence_rejected(self):
        self.profile['publications'][0]['source']='made-up'
        with self.assertRaises(ValueError):validate_profile(self.profile)
    def test_html_is_escaped(self):
        self.assertEqual(e('<script>alert("x")</script>'),'&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;')
    def test_removals_cover_additional_records(self):
        old=copy.deepcopy(self.profile);self.profile['additional'][0]['items'].pop()
        self.assertTrue(removals(old,self.profile))
    def test_important_academic_service_cannot_silently_disappear(self):
        service=next(x for x in self.profile['additional'] if x['id']=='reviews')
        service['items']=[x for x in service['items'] if 'Aptitude Colloquium' not in x['title']]
        with self.assertRaisesRegex(ValueError,'protected record'):validate_profile(self.profile)
    def test_changed_academic_service_is_reported_for_homepage_review(self):
        old=copy.deepcopy(self.profile)
        service=next(x for x in self.profile['additional'] if x['id']=='reviews')
        service['items'][0]['summary']+=' Additional verified detail.'
        report=compare(old,self.profile)
        self.assertIn('Updated additional.reviews: Invited Expert',report)
        self.assertIn('Reconcile content/showcase.json',report)
    def test_curated_card_cannot_reference_missing_credential(self):
        showcase=json.loads((ROOT/'content/showcase.json').read_text())
        showcase['credentials'][0]['record']['title']='Unsupported award'
        with self.assertRaisesRegex(ValueError,'protected record'):validate_showcase(showcase,self.profile)
    def test_curated_appearance_rejects_unsafe_link(self):
        showcase=json.loads((ROOT/'content/showcase.json').read_text())
        next(item for item in showcase['appearances'] if item['extra'])['extra'][0]['url']='javascript:alert(1)'
        with self.assertRaisesRegex(ValueError,'Unsafe showcase URL'):validate_showcase(showcase,self.profile)
    def test_all_profile_detail_is_present_in_generated_pages(self):
        pages={name:html.unescape((ROOT/name).read_text()) for name in ['index.html','profile.html','research.html','work.html','recognition.html','speaking.html']}
        groups=[(key,self.profile[key]) for key in ['experience','appointments','education','publications','talks','awards','certifications']]
        groups.extend((section['id'],section['items']) for section in self.profile['additional'])
        for section,items in groups:
            page=pages['research.html' if section=='publications' else 'profile.html']
            for item in items:
                for detail in item['details']:
                    for point in detail['points']:self.assertIn(point,page)
        for name in ['Qatar Airways','Unilever','Barry Callebaut','Brussels Airport Company','Cleveland Clinic Abu Dhabi','Adidas','Co-op','Currys','PPG Industries','Reckitt','Syngenta Group']:
            self.assertIn(name,pages['index.html'])
    def test_homepage_uses_current_role_and_keeps_career_history(self):
        homepage=(ROOT/'index.html').read_text()
        profile_page=(ROOT/'profile.html').read_text()
        self.assertIn(f'<p class="current-role">{e(self.profile["role"])}<br>',homepage)
        current, previous=self.profile['experience'][:2]
        self.assertIn(f'<h3>{e(current["title"])}</h3>',profile_page)
        self.assertIn(f'<h3>{e(previous["title"])}</h3>',profile_page)
        self.assertIn('profile.html#experience-lead-data-scientist',homepage)
    def test_empty_detail_group_rejected(self):
        enterprise_case_record(self.profile)['details'][0]['points']=[]
        with self.assertRaisesRegex(ValueError,'Empty detail'):validate_profile(self.profile)
    def test_downloads_validate_against_the_original_pdf(self):
        downloads=json.loads((ROOT/'content/downloads.json').read_text())
        validate_downloads(downloads,self.profile)
        downloads[0]['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'PDF integrity mismatch'):validate_downloads(downloads,self.profile)
    def test_download_cannot_escape_the_paper_directory(self):
        downloads=json.loads((ROOT/'content/downloads.json').read_text())
        downloads[0]['file']='content/profile.json'
        with self.assertRaisesRegex(ValueError,'Invalid local PDF path'):validate_downloads(downloads,self.profile)
    def test_docx_extraction(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'my CV.docx'
            xml='<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>'+('Professional experience and research. '*8)+'</w:t></w:r></w:p></w:body></w:document>'
            with zipfile.ZipFile(path,'w') as archive:archive.writestr('word/document.xml',xml)
            self.assertIn('Professional experience',extract(path))
    def test_empty_document_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'cv.txt';path.write_text('')
            with self.assertRaises(ValueError):extract(path)

class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)/'site';self.root.mkdir()
        for name in ['scripts','content','assets','templates']:shutil.copytree(ROOT/name,self.root/name)
        for name in ['index.html','research.html','profile.html','work.html','recognition.html','speaking.html']:shutil.copy(ROOT/name,self.root/name)
        self.cv=self.root/'sample CV.txt';self.cv.write_text('Dr. Joyjit Chatterjee\nLead Data Scientist at EPAM Systems.\n'+('Research in explainable AI and knowledge graphs. '*6))
        self.invoke(str(self.cv),'--prepare-only')
        self.run=next((self.root/'.cv-refresh').iterdir())
        self.metadata=json.loads((self.run/'metadata.json').read_text())
        self.result={'profile':json.loads((self.root/'content/profile.json').read_text()),'notes':['Refreshed from the supplied CV.'],'unresolved':[]}
        self.result['profile']['updated']=self.metadata['date']
        for talk in self.result['profile']['talks']:
            if talk['status']=='upcoming':
                try:event=dt.datetime.strptime(talk['date'],'%d %b %Y').date()
                except ValueError:continue
                if event<dt.date.fromisoformat(self.metadata['date']):talk['status']='past-scheduled'
        self.result['profile']['about']+=' Research interests include trustworthy AI.'
        self.result['profile']['experience'][0]['source']=self.metadata['sources'][0]['id']
        self.candidate=self.run/'candidate.json'
    def tearDown(self):self.temp.cleanup()
    def invoke(self,*args,ok=True):
        r=subprocess.run([sys.executable,str(self.root/'scripts/refresh_cv.py'),*args],capture_output=True,text=True)
        self.assertEqual(r.returncode==0,ok,r.stdout+r.stderr);return r
    def apply(self,ok=True):
        self.candidate.write_text(json.dumps(self.result))
        return self.invoke('--run',str(self.run),'--candidate',str(self.candidate),'--apply',ok=ok)
    def test_apply_builds_and_records_sources(self):
        self.apply()
        self.assertIn('Research interests include trustworthy AI.',(self.root/'profile.html').read_text())
        self.assertTrue((self.run/'report.md').exists())
        self.assertIn(self.metadata['sources'][0]['id'],(self.root/'content/sources.json').read_text())
    def test_import_preserves_curated_media_and_flags_changed_case(self):
        downloads=(self.root/'content/downloads.json').read_bytes()
        showcase=(self.root/'content/showcase.json').read_bytes()
        media=(self.root/'content/media.json').read_bytes()
        record=enterprise_case_record(self.result['profile'])
        record['summary']+=' New delivery responsibilities.'
        self.apply()
        self.assertEqual(downloads,(self.root/'content/downloads.json').read_bytes())
        self.assertEqual(showcase,(self.root/'content/showcase.json').read_bytes())
        self.assertEqual(media,(self.root/'content/media.json').read_bytes())
        self.assertIn(f"Reconcile content/showcase.json with changed record: {record['title']}",(self.run/'report.md').read_text())
        portfolio=''.join((self.root/name).read_text() for name in ['index.html','work.html','recognition.html','speaking.html','research.html'])
        for text in ['ETH Zurich','Aptitude Colloquium','British Data Awards','Low to Grow','Read PDF']:
            self.assertIn(text,portfolio)
    def test_unresolved_leaves_content_untouched(self):
        before=(self.root/'content/profile.json').read_bytes();self.result['unresolved']=['Conflicting dates.'];self.apply(ok=False)
        self.assertEqual(before,(self.root/'content/profile.json').read_bytes())
    def test_stale_baseline_rejected(self):
        path=self.root/'content/profile.json';path.write_text(path.read_text()+'\n');before=path.read_bytes();self.apply(ok=False)
        self.assertEqual(before,path.read_bytes())
    def test_history_loss_rejected(self):
        self.result['profile']['publications'].pop();self.apply(ok=False)
    def test_cv_import_cannot_silently_summarise_away_work_details(self):
        enterprise_case_record(self.result['profile'])['details'][0]['points'].pop()
        before=(self.root/'content/profile.json').read_bytes()
        self.apply(ok=False)
        self.assertEqual(before,(self.root/'content/profile.json').read_bytes())
    def test_build_failure_rolls_back(self):
        before={p:(self.root/p).read_bytes() for p in ['content/profile.json','content/sources.json','index.html']}
        (self.root/'templates/base.html').write_text('$unknown_variable')
        self.apply(ok=False)
        for path,value in before.items():self.assertEqual(value,(self.root/path).read_bytes())
if __name__=='__main__':unittest.main()

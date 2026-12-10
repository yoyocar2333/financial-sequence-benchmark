"""Resolve the active conference manuscript without overwriting preserved editorial baselines."""
import json,shutil
from pathlib import Path

def resolve(bundle):
 bundle=Path(bundle)
 author_source=bundle/'CURRENT_SOURCE.json'
 if author_source.exists() and json.loads(author_source.read_text()).get('authoritative_format')=='docx':
  raise ValueError('Current manuscript is an author-edited Word document. Preserve its bytes; default regeneration is disabled. Use an explicit historical source bundle and a new output directory for historical replay.')
 if (bundle/'PAPER_TEMPLATE.md').exists() or (bundle/'REVISED_PAPER_TEMPLATE.md').exists():return bundle
 path=bundle/'ACTIVE_MANUSCRIPT.json'
 if path.exists():
  selection=json.loads(path.read_text())
  if selection.get('authoritative_format')=='docx':
   raise ValueError('Current manuscript is an author-edited Word document; do not overwrite it with the former V4 generator. Explicit historical bundles remain reproducible.')
  return bundle/selection['source_directory']
 return None

def revision(bundle):
 for name in ['audits/MANUSCRIPT_METADATA.json','audits/BASELINE_RECORD.json']:
  p=Path(bundle)/name
  if p.exists():
   stage=json.loads(p.read_text()).get('stage','')
   if stage in ['ICEIB2027_R2','ICEIB2027_R3','ICEIB2027_R4','ICEIB2027_R5','ICEIB2027_R6','ICEIB2027_R7','ICEIB2027_R8']:return stage.rsplit('_',1)[-1].lower()
 return 'r2'

def build(repo,out):
 current=resolve(Path(repo)/'research/ICEIB2027')
 if current is None:raise ValueError('No active conference source registered')
 third=(current/'PAPER_TEMPLATE.md').exists()
 import importlib
 wordfit=(current/'WORD_FIT_PROFILE.json').exists()
 main=importlib.import_module('iceib2027_wordfit_build' if wordfit else 'iceib2027_'+revision(current)+'_build').main
 if Path(out).resolve()!=(current.resolve()):
  if Path(out).exists():raise FileExistsError('Choose a new output directory; original conference baseline is preserved')
  Path(out).mkdir(parents=True)
  names=['PAPER_TEMPLATE.md','ABSTRACT.md','EVIDENCE_VERSION.json'] if third else ['REVISED_PAPER_TEMPLATE.md','ICEIB2027_REVISED_ABSTRACT.md']
  if revision(current) in ['r6','r7','r8']:
   if revision(current) in ['r7','r8']:names.append('EXTENDED_ABSTRACT.md')
   names.append('REFERENCES.json');shutil.copytree(current/'figures',Path(out)/'figures')
  if wordfit:names.append('WORD_FIT_PROFILE.json')
  for name in names:shutil.copy2(current/name,Path(out)/name)
  if third:
   (Path(out)/'audits').mkdir()
   if revision(current)=='r8':
    for name in ['BASELINE_RECORD.json','NEWS_COMMON_COHORT.json']:shutil.copy2(current/'audits'/name,Path(out)/'audits'/name)
   if revision(current)=='r3':
    (Path(out)/'tables').mkdir();shutil.copy2(current/'tables/CALIBRATION_SUMMARY.csv',Path(out)/'tables/CALIBRATION_SUMMARY.csv')
 main(Path(repo),Path(out))

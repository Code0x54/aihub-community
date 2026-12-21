"""Build Windows installer. Supply KIT, --online or a reviewed Python layout, and OUTPUT."""
import sys,zipfile,subprocess,hashlib,re,json,shutil,email
from pathlib import Path
here=Path(__file__).resolve().parent
kit,python,out=[Path(x).absolute() for x in sys.argv[1:]]
assert all(f.resolve()==f for f in [kit,python,out])
src=here.parent
out.mkdir()
app=out/'bundle'
app.mkdir()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
def copy(a,b):
 assert a.resolve()==a and a.is_file() and not b.exists()
 b.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(a,b)
online=sys.argv[2]=="--online"
pins=json.loads((here/"downloads.json").read_bytes())
packages=[]
checks=json.loads((kit/'checksums.json').read_bytes())
for name,digest in checks.items():
 f=kit/name
 assert f.is_relative_to(kit) and '..' not in Path(name).parts and h(f)==digest
 if online and name.startswith("wheels/"):
  url,sha=pins[f.name]
  assert url.startswith("https://files.pythonhosted.org/") and url.endswith("/"+f.name) and sha==digest
  packages.append([name,url,sha.upper()])
  continue
 copy(f,app/name)
copy(kit/'checksums.json',app/'checksums.json')
for f in ('LICENSE','THIRD_PARTY.md'):copy(src/f,app/f)
if not online:
 # Ship a private Python home. Exclude user modules, bytecode, test tools and Tk.
 for name in ('LICENSE.txt','python.exe','pythonw.exe','python3.dll','python312.dll','vcruntime140.dll','vcruntime140_1.dll'):
  copy(python/name,app/'Python'/name)
 for directory in ('DLLs','Lib'):
  for f in sorted((python/directory).rglob('*')):
   rel=f.relative_to(python)
   if f.is_file() and f.suffix!='.pyc' and not set(rel.parts).intersection({'__pycache__','site-packages','idlelib','tkinter','turtledemo','tests','test'}) and not f.name.startswith(('tk86','tcl86','_tkinter')):
    copy(f,app/'Python'/rel)
notes=app/'Notices'
notes.mkdir()
db=[]
for f in sorted(app.rglob('*.whl')):
 with zipfile.ZipFile(f) as z:
  meta=email.message_from_bytes(z.read(next(n for n in z.namelist() if n.endswith('.dist-info/METADATA'))))
  name=meta['Name']
  dest=notes/f.stem
  dest.mkdir()
  texts={}
  for n in z.namelist():
   if n.endswith('/') or not re.search(r'(?i)(license|copying|copyright|notice|authors)',Path(n).name):continue
   if n.endswith(('.py','.pyi','.exe','.dll','.pyd')):continue
   data=z.read(n)
   key=str(len(texts)+1)+'.txt'
   (dest/key).write_bytes(data)
   texts[key]=n
  if not texts and len(meta.get('License',''))>150:
   texts['license.txt']='METADATA'
   (dest/'license.txt').write_text(meta['License'],'utf8')
  assert texts,f
  db.append(dict(name=name,version=meta['Version'],wheel=f.relative_to(app).as_posix(),sha256=h(f),license=(meta.get('License-Expression') or meta.get('License') or 'See enclosed terms').splitlines()[0][:90],files=texts))
write(notes/'index.json',db)
tags=['en','ko','ja','zh-CN','de','fr','es','pt-BR']
rows=json.loads((here/'locales.json').read_bytes())
code=(here/'Community.cs').read_text('utf8').replace("CATALOG_DATA","new string[][] {"+','.join("new string[]{"+','.join(json.dumps(x,ensure_ascii=False) for x in rows[t])+"}" for t in tags)+"}")
if online:
 assert len(packages)==len(pins)>0
 code=code.replace("PACKAGE_DATA","new string[][] {"+','.join('new string[]{'+','.join(map(json.dumps,row))+'}' for row in packages)+'}')
 code="#define ONLINE\n"+code
old=json.loads((here/'previous.json').read_bytes())
assert all('..' not in n and not n.startswith(('/','MyHub/')) and len(v)==64 for n,v in old.items())
code=code.replace('OLD_FILES','new Dictionary<string,string> {'+','.join('{'+json.dumps(n)+','+json.dumps(v.upper())+'}' for n,v in old.items())+'}')
later=json.loads((here/'previous024.json').read_bytes())
code=code.replace('VERSION_024','new Dictionary<string,string> {'+','.join('{'+json.dumps(n)+','+json.dumps(v.upper())+'}' for n,v in later.items())+'}')
def compile_app(path,source,*args):
 cs=out/(path.stem+'.cs')
 cs.write_text(source,'utf-8-sig')
 subprocess.run(['C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe','/nologo','/target:winexe','/platform:x64','/r:System.Windows.Forms.dll','/r:System.Drawing.dll','/r:System.IO.Compression.dll','/r:Microsoft.CSharp.dll','/out:'+str(path),*args,cs],check=True)
compile_app(app/'Start.exe',code)
files={x.relative_to(app).as_posix():h(x) for x in sorted(app.rglob('*')) if x.is_file()}
if online:
 version=re.search(r'^VERSION = "([0-9.]+)"$',(app/'updates.py').read_text('utf8'),re.M)[1]
 write(app/'desktop-release.json',dict(version=version,files=files))
 files['desktop-release.json']=h(app/'desktop-release.json')
write(out/'contents.json',files)
archive=out/'payload.zip'
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
 for n in files:z.write(app/n,n)
exe=out/'AIHub-Community.exe'
compile_app(exe,code.replace('ARCHIVE_DIGEST',h(archive).upper()),'/define:SETUP','/resource:'+str(archive)+',payload')
(out/'SHA256SUMS').write_text(h(exe)+'  '+exe.name+'\n','ascii')
print(len(files),len(db),exe.stat().st_size,h(exe))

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
owned=[p.relative_to(app).as_posix() for p in sorted(app.rglob('*')) if p.is_file() and not p.relative_to(app).parts[0] in ('Python','wheels')]
owned+=['Start.exe','desktop-release.json']
maintenance=(here/'Maintenance.cs').read_text('utf8').replace("OWNED_PATHS","new string[]{"+','.join(map(json.dumps,owned))+"}")
code=code.replace("partial class Community : Form",maintenance+"\npartial class Community : Form")
if online:
 assert len(packages)==len(pins)>0
 code=code.replace("PACKAGE_DATA","new string[][] {"+','.join('new string[]{'+','.join(map(json.dumps,row))+'}' for row in packages)+'}')
 code="#define ONLINE\n"+code
old=json.loads((here/'previous.json').read_bytes())
assert all('..' not in n and not n.startswith(('/','MyHub/')) and len(v)==64 for n,v in old.items())
code=code.replace('OLD_FILES','new Dictionary<string,string> {'+','.join('{'+json.dumps(n)+','+json.dumps(v.upper())+'}' for n,v in old.items())+'}')
later=json.loads((here/'previous024.json').read_bytes())
code=code.replace('VERSION_024','new Dictionary<string,string> {'+','.join('{'+json.dumps(n)+','+json.dumps(v.upper())+'}' for n,v in later.items())+'}')
code=code.replace("VERSION_025",'new Dictionary<string,string> {{"aihub_community-0.2.3-py3-none-any.whl","E7DB0468C8E65D9C80E260A455868C2DAA4EDCE676E0417549CF79D883A4DF9B"},{"aihub_community-0.2.3.tar.gz","591C71E0FCAD5601E13CFF20F4A232811BC57196C41426EB4218C29B6D99252F"},{"checksums.json","610E6298DE96FCD2F0D3A2A26B92E6E6B7C1EEB23CD17E3AF54ADAFA15B85B88"},{"desk_worker.py","44026189DD0C91FDBF1FCBE9420C3A40650194E8194ADE03566DE1D4D93D9A7E"},{"desktop.py","91DAFAE421EC97396CDE0EDDCB1BE645A0714CE0488ADD693C53CF3FF7CAC80C"},{"LICENSE","CFC7749B96F63BD31C3C42B5C471BF756814053E847C10F3EB003417BC523D30"},{"manage.py","246EBC0749426C5EC502B0B664248F6E28858696DD6B89E0AD82AC6E0B0716DF"},{"Notices/aihub_community-0.2.3-py3-none-any/1.txt","CFC7749B96F63BD31C3C42B5C471BF756814053E847C10F3EB003417BC523D30"},{"Notices/index.json","ACEF433F832404085CBB5D9E70BF771C14CADB2B65B9D89C7802B4F81D4157F0"},{"preferences.py","D570115EB9D6D80ED58FBBC6DBBD5A92E34ACDB3D5D8CF36B10DF03888EE59B8"},{"requirements.lock","AC20E61BB2DA1C1B1C87205A3DD1DDDE704DA40DCC2E2F113B319FFB65735450"},{"START-HERE.txt","EA4659A39A42AE2DDEAF93764E80EE0289A2AE1035D12B4BD5496B57A4DC42EE"},{"Start.cmd","4BCCBEFD3E9DD8908F08AFD5D67BDB92C7CA8E84BD38FFA28AEEF4A42578FDAF"},{"Start.exe","F9C3C94FF946656928D2FD92CA76B9B1457E850B04680F1A285CB17AAC01DDEC"},{"START.md","EA4659A39A42AE2DDEAF93764E80EE0289A2AE1035D12B4BD5496B57A4DC42EE"},{"start.sh","3382C7E1F2F6721EF8CF04709C2F30D9744FBDDE4869AEC782AB228E7C33A59D"},{"THIRD_PARTY.md","28CB91F5BDF88AD08A7A38453C4874B7CFC7A6D953054C95E4D513D1CC391544"},{"ui/app.js","103E8F82C58580B192BC9232FE65A0996680105F2EAE069D16594CB2293471CA"},{"ui/index.html","34B2C8941C1E97EAEF1EC6D83D0D06F980F6EEE92CA25E9A7A55FF94106410D7"},{"ui/locale.js","CBAB7634B2D977CB700B38D5F19A7D7D91DEFFF725F4460CFDC3A6F53BB79113"},{"ui/messages.json","B3E0BCAE38DD8E362D27C618C234FE6C8FDFF6B87772216EA3BC9B7C980CC8B3"},{"ui/style.css","1A5E7489983BFED96B9374CE75394EAB235AB811A9DD9396D48FB71D028183BD"},{"ui/upgrade.html","6595FBF09C99484F3095930650039646492BC122C6F695FFF952A174BD8EFBAB"},{"ui/upgrade.js","8684825E6C4DC7A588D0498A21FCE85E43ECBC110D66AB0587901D9BC508006B"},{"updates.py","EB004B0603B5F5E824E9AA226A90E4C13D9A91CF2B71EBF7E7310DA5B01DF4AE"},{"upgrade.py","AC06B47236FA29A988D0FA0527BCB2C1B7FC205A8FE6EA4AD3F13E6403D3E2B1"},{"desktop-release.json","4A7580C53BE4BEE022982D67B7B4FA954BBED9A1C531F0542872E39989A85F68"}}')
last=json.loads((here/"previous026.json").read_bytes())
code=code.replace('VERSION_026','new Dictionary<string,string> {'+','.join('{'+json.dumps(n)+','+json.dumps(v.upper())+'}' for n,v in last.items())+'}')
prior=json.loads((here/'previous027.json').read_bytes())
code=code.replace('VERSION_027','new Dictionary<string,string> {'+','.join('{'+json.dumps(n)+','+json.dumps(v.upper())+'}' for n,v in prior.items())+'}')
prior=json.loads((here/'previous028.json').read_bytes())
code=code.replace('VERSION_028','new Dictionary<string,string> {'+','.join('{'+json.dumps(n)+','+json.dumps(v.upper())+'}' for n,v in prior.items())+'}')
prior=json.loads((here/'previous030.json').read_bytes())
code=code.replace('VERSION_030','new Dictionary<string,string> {'+','.join('{'+json.dumps(n)+','+json.dumps(v.upper())+'}' for n,v in prior.items())+'}')
def compile_app(path,source,*args):
 cs=out/(path.stem+'.cs')
 cs.write_text(source,'utf-8-sig')
 subprocess.run(['C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe','/nologo','/target:winexe','/platform:x64','/r:System.Windows.Forms.dll','/r:System.Drawing.dll','/r:System.IO.Compression.dll','/r:Microsoft.CSharp.dll','/out:'+str(path),*args,cs],check=True)
# Only the three Microsoft runtime DLLs and their distribution notices ship.
from urllib.request import urlopen
sdk=out/'webview2.nupkg'
sdk_version="1.0.4402.50"
url=f"https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/{sdk_version}/microsoft.web.webview2.{sdk_version}.nupkg"
with urlopen(url,timeout=45) as r:sdk.write_bytes(r.read(32*1024*1024))
if h(sdk)!="ce932a5fc2e49a050839434eec3d31f8ff0b7cb8e2ffcc79cb541b256f4b1f2b":
 raise ValueError("Unexpected WebView2 package digest")
with zipfile.ZipFile(sdk) as z:
 parts=['lib/net462/Microsoft.Web.WebView2.Core.dll','lib/net462/Microsoft.Web.WebView2.WinForms.dll','runtimes/win-x64/native/WebView2Loader.dll','LICENSE.txt','NOTICE.txt']
 for name in parts:(out/Path(name).name).write_bytes(z.read(name))
window=out/'AIHubWindow.exe'
compile_app(window,(here/'Workspace.cs').read_text('utf8'),*['/r:'+str(out/Path(n).name) for n in parts[:2]])
native=out/'workspace.zip'
with zipfile.ZipFile(native,'x',zipfile.ZIP_DEFLATED) as z:
 for n in [window]+[out/Path(k).name for k in parts]:z.write(n,n.name)
code=code.replace("WINDOW_DIGEST",h(native).upper())
compile_app(app/'Start.exe',code,'/resource:'+str(native)+',workspace')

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

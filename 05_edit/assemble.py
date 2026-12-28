"""Restore the 14 independent RGB16 frame volumes. Offline by default.
Examples from the project root:
  python3 -B 05_edit/assemble.py --list
  python3 -B 05_edit/assemble.py --dir ../downloads --only S08 S09 S10
  python3 -B 05_edit/assemble.py --download
The last command reads only this project's published release, one archive at
a time, with no login. Output files are never overwritten.
"""
import argparse,hashlib,json,re,shutil,sys,tempfile,zipfile,os
from pathlib import Path
from urllib.parse import urlsplit
import urllib.request,urllib.error
ROOT=Path(__file__).resolve().parents[1]
BASE='https://github.com/averygu/uvoa-rinse-4655/releases/download/v1.0.0/'
INDEX=ROOT/'04_render/Volumes.json'
def must(value,reason):
    if not value:raise ValueError(reason)
def sha(file):
    h=hashlib.sha256()
    with open(file,'rb')as f:
        for p in iter(lambda:f.read(1024*1024),b''):h.update(p)
    return h.hexdigest()
def checked_file(p):
    must(p.is_file()and not p.is_symlink(),'Expected regular file: '+p.name)
def volumes():
    checked_file(INDEX)
    x=json.loads(INDEX.read_text(encoding='utf-8'))
    must(x['project']=='UVOA 01' and x['frames']==1440 and x['version']=='1.0.0','Check volume index edition')
    rows=x['volumes'];cut=json.loads((ROOT/'05_edit/Cut.json').read_text(encoding='utf-8'))['edits']
    must(len(rows)==len(cut)==14,'Check reel count')
    start=1
    for n,(v,d) in enumerate(zip(rows,cut),1):
        k='S%02d'%n
        must(v['shot']==d['shot']==k and v['first']==d['first']==start and v['last']==d['last'],'Cut mismatch '+k)
        must(v['last']-v['first']+1==v['frames']==d['frames']>0,'Frame count '+k)
        must(v['name']=='UVOA-01-'+k+'.zip' and v['url']==BASE+v['name'],'Unknown volume '+k)
        must(0<v['bytes']<2147483648 and re.fullmatch('[a-f0-9]{64}',v['sha256']),'Size or digest '+k)
        start=v['last']+1
    must(start==1441,'Check last frame')
    return rows
class OnlyRelease(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        t=urlsplit(newurl)
        must(t.scheme=='https' and not t.username and not t.password and t.port in (None,443)
             and t.hostname in ('github.com','release-assets.githubusercontent.com','objects.githubusercontent.com'),
             'Unexpected redirect. Download the release files by hand.')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(v,path):
    opener=urllib.request.build_opener(OnlyRelease)
    remain=v['bytes']
    try:
        with opener.open(v['url'],timeout=120)as src,open(path,'xb') as dst:
            while remain>0:
                data=src.read(min(remain,1024*1024))
                if not data:break
                dst.write(data);remain-=len(data)
            must(remain==0 and not src.read(1),'Unexpected transfer size')
    except (urllib.error.URLError,TimeoutError,OSError) as e:
        raise ValueError('Cannot download '+v['name']+' ('+type(e).__name__+'). Save it manually and use --dir.') from None
def hashes():
    d={}
    for line in (ROOT/'Checksums.sha256').read_text(encoding='utf-8').splitlines():
        h,f=line.split('  ',1)
        must(re.fullmatch('[a-f0-9]{64}',h) and f not in d,'Check index format')
        d[f]=h
    must(sha(INDEX)==d['04_render/Volumes.json'],'Volume index digest mismatch')
    return d
def existing(folder,names,checks):
    found=set()
    for name in names:
        p=folder/Path(name).name
        if p.exists()or p.is_symlink():
            checked_file(p)
            must(sha(p)==checks[name],'Existing file differs, please use a clean project copy: '+name)
            found.add(name)
    return found
def restore(v,checks,source,download):
    k=v['shot']
    render=ROOT/'04_render'
    must(not render.is_symlink()and render.is_dir(),'04_render must be a real directory')
    folder=render/k
    must(not folder.is_symlink(),'No symlink output')
    names=['04_render/%s/UVOA_%04d.png'%(k,j) for j in range(v['first'],v['last']+1)]
    must(all(n in checks for n in names),'Missing hash data for '+k)
    folder.mkdir(exist_ok=True)
    have=existing(folder,names,checks)
    if len(have)==len(names):
        print(k,'already complete and verified');return
    path=source/v['name']
    with tempfile.TemporaryDirectory(dir=render,prefix='.reading-')as temp:
        if not path.exists()and download:
            path=Path(temp)/v['name']
            must(shutil.disk_usage(render).free>2*v['bytes']+32*1024**2,'Not enough disk space')
            print('Downloading',v['name'],flush=True);fetch(v,path)
        checked_file(path)
        must(path.stat().st_size==v['bytes'] and sha(path)==v['sha256'],'ZIP digest mismatch '+v['name'])
        with zipfile.ZipFile(path)as z:
            must(z.namelist()==names,'Unexpected paths or extra files in '+k)
            for name in names:
                spec=z.getinfo(name)
                must(spec.compress_type==zipfile.ZIP_STORED and spec.file_size==spec.compress_size
                     and 0<spec.file_size<10*1024*1024,'Bad PNG size '+name)
                if name in have:continue
                content=z.read(spec)
                must(hashlib.sha256(content).hexdigest()==checks[name],'Frame digest '+name)
                tmp=Path(temp)/'frame.part'
                tmp.write_bytes(content)
                dst=folder/Path(name).name
                try:
                    os.link(tmp,dst)
                except FileExistsError:
                    raise ValueError('Destination was occupied while unpacking: '+name)
                except OSError:
                    # Volumes without hard links still get exclusive creation.
                    with dst.open('xb')as f:f.write(content)
                tmp.unlink()
        must(len(existing(folder,names,checks))==len(names),'Incomplete restore '+k)
        print(k,len(names),'frames verified')
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--dir',type=Path,default=ROOT.parent,help='folder containing the 14 ZIP files')
    ap.add_argument('--only',nargs='+',help='shot IDs such as S08 S09 S10')
    ap.add_argument('--download',action='store_true',help='opt in to anonymous HTTPS downloads of missing ZIP files')
    ap.add_argument('--list',action='store_true',help='display URLs, byte counts and SHA-256 without writing files')
    opt=ap.parse_args()
    rows=volumes();checks=hashes()
    if opt.only:must(set(opt.only)<={v['shot'] for v in rows},'Unknown shot code')
    for v in rows:
        if opt.only and v['shot'] not in opt.only:continue
        if opt.list:print(v['url'],v['bytes'],v['sha256'])
        else:restore(v,checks,opt.dir,opt.download)
    if not opt.list and not opt.only:
        print('All 1,440 RGB16 frames available. Verify the complete project with python3 -B 05_edit/delivery.py check.')
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError,zipfile.BadZipFile)as e:
        print('Stopped:',e,file=sys.stderr);sys.exit(1)

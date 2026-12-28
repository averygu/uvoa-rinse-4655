"""Render from the editable .blend using Blender's documented command line.

A separate, ordinary Python 3.10+ utility. No in-app Python, addon or custom loader.
No arguments beyond the requested frames are forwarded to the renderer.
"""
from pathlib import Path
import argparse, hashlib, json, re, shutil, struct, subprocess, tempfile
import delivery as post

PROJECT = post.ROOT / '01_project/UVOA.blend'
FIELDS = ('first', 'middle', 'last', 'proof')

def frames(wanted):
    edits = post.cut()
    found = set()
    for token in wanted or ['proof']:
        if token in ('all', 'contact', 'proof'):
            for e in edits:
                if token == 'all':
                    found.update(range(e['first'], e['last'] + 1))
                else:
                    found.update(e[k] for k in (FIELDS[:3] if token == 'contact' else ('proof',)))
        elif re.fullmatch(r'S(?:0[1-9]|1[0-4])', token):
            e = edits[int(token[1:])-1]
            found.update(range(e['first'], e['last']+1))
        elif re.fullmatch(r'[0-9]{1,4}(?:-[0-9]{1,4})?', token):
            pair = [int(n) for n in token.split('-')]
            post.require(1 <= pair[0] <= pair[-1] <= 1440, 'Out of range: '+token)
            found.update(range(pair[0],pair[-1]+1))
        else:
            raise ValueError('Choose proof, contact, all, S01 to S14 or frames 1 to 1440')
    jobs = []
    for e in edits:
        chosen = [i for i in range(e['first'],e['last']+1) if i in found]
        if chosen:
            jobs.append((e,chosen))
    post.require(jobs and sum(len(q) for _,q in jobs)==len(found),'Empty or overlapping timeline')
    return jobs

def folder_for_output(raw):
    post.require(not raw.is_symlink() and not raw.exists(), 'Use a new directory')
    p=raw.resolve()
    post.require(p.parent.is_dir(), 'Destination parent must exist')
    post.require(post.ROOT!=p and post.ROOT not in p.parents and p not in post.ROOT.parents,
                 'Write outside the original project')
    post.require('#' not in str(p) and '\n' not in str(p) and '\r' not in str(p), 'Invalid output path')
    return p

def pin():
    pairs=[row.split('  ',1) for row in (post.ROOT/'Checksums.sha256').read_text(encoding='utf-8').splitlines()]
    keys={n:h for h,n in pairs}
    post.require(len(keys)==len(pairs),'Duplicate digest')
    source=[PROJECT,*sorted((post.ROOT/'03_cache/Surface').glob('*.abc'))]
    post.require(len(source)==8,'Seven cache strips required')
    for p in source:
        key=p.relative_to(post.ROOT).as_posix()
        post.require(p.is_file() and not p.is_symlink(),key)
    return keys, source

def output_bytes(raw):
    post.inspect_png(raw,1280,720,16)
    data=raw.read_bytes()
    parts=[data[:8]]
    at=8
    chunks=[]
    while at<len(data):
        size,kind=struct.unpack_from('>I4s',data,at)
        end=at+12+size
        if kind not in {b'tEXt',b'iTXt',b'zTXt',b'tIME',b'eXIf'}:
            post.require(kind in {b'IHDR',b'gAMA',b'sRGB',b'cHRM',b'oFFs',b'pHYs',b'IDAT',b'IEND'},'Unexpected PNG chunk')
            parts.append(data[at:end])
            chunks.append(kind)
        at=end
    post.require(chunks[0]==b'IHDR' and b'IDAT' in chunks and chunks[-1]==b'IEND','Incomplete image')
    return b''.join(parts)

def render(args):
    tasks=frames(args.select)
    for edit,ids in tasks:
        print(edit['scene'],len(ids),'frame(s)',ids[0],ids[-1],flush=True)
    if args.out is None:
        print('Plan only. To render, add --out with a new directory outside the project.')
        return
    out=folder_for_output(args.out)
    binary=shutil.which(args.blender)
    post.require(binary,'Point --blender to the Blender 5.2.6 LTS executable')
    binary=str(Path(binary).resolve())
    version=subprocess.check_output([binary,'--version'],text=True).splitlines()[0]
    post.require(version.strip()=='Blender 5.2.6 LTS','Use the agreed version. Found '+version)
    hashes,inputs=pin()
    for p in inputs:
        if not args.edited:
            post.require(post.sha(p)==hashes[p.relative_to(post.ROOT).as_posix()],
                         'Source changed. Work on a copy and use --edited for deliberate revisions.')
    out.mkdir(exist_ok=False)
    report={'application':version,'native_command_line':True,'automatic_scripts':False,
            'project_sha256':post.sha(PROJECT),'edited':args.edited,'frames':[]}
    for edit,ids in tasks:
        sub=out/edit['shot']
        sub.mkdir()
        with tempfile.TemporaryDirectory(dir=out,prefix='work-') as staging:
            stage=Path(staging)
            argv=[binary,'--background','--factory-startup','--offline-mode','--disable-autoexec',
                  '--threads',str(args.threads),str(PROJECT),'--scene',edit['scene'],
                  '--render-output',str(stage/'UVOA_####'),'--render-frame',','.join(map(str,ids))]
            subprocess.run(argv,check=True)
            for i in ids:
                name='UVOA_%04d.png'%i
                dst=sub/name
                rel='04_render/'+edit['shot']+'/'+name
                b=output_bytes(stage/name)
                digest=hashlib.sha256(b).hexdigest()
                match=digest==hashes[rel]
                with dst.open('xb') as fp:
                    fp.write(b)
                report['frames'].append({'shot':edit['shot'],'frame':i,'sha256':digest,'identical':match})
    report['identical_count']=sum(e['identical']for e in report['frames'])
    with (out/'Rendered.json').open('x',encoding='utf-8') as fp:
        json.dump(report,fp,indent=2)
        fp.write('\n')
    print('Original PNG digests matched:',report['identical_count'],'of',len(report['frames']))
    if args.strict:
        post.require(report['identical_count']==len(report['frames']),'Different render. Compare source, device and settings.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('select',nargs='*',help='proof, contact, all, S08, 786, 922-925 or a combination')
    p.add_argument('--out',type=Path,help='new folder outside the original. Omitting this option only prints the plan')
    p.add_argument('--blender',default='blender',help='executable of Blender 5.2.6 LTS')
    p.add_argument('--threads',type=int,default=2,choices=range(1,65),metavar='1..64')
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--edited',action='store_true',help='allow changes to the editable .blend and its 7 ABCs on a working copy')
    mode.add_argument('--strict',action='store_true',help='require byte-for-byte PNG identities (same device and settings)')
    render(p.parse_args())

if __name__=='__main__':
    main()

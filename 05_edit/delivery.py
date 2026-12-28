"""Conform the camera renders, never a retimed or frame-interpolated approximation.

Python 3.10+, FFmpeg and FFprobe with libx264, zscale.
For board generation only, install Pillow in the environment you control.
"""
from pathlib import Path
from fractions import Fraction
import argparse,hashlib,json,csv,io,sys,zlib,struct,os,subprocess,shutil
# The approved camera timeline is data. Editing never loads the modelling code.
APPROVED_CUT='da65b96c29f514672fa716dcaa6062d24b2aea8e20b6c373e9477b88588157a9'

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
PREVIEW=ROOT/'08_preview'
MASTER=ROOT/'04_render'
FPS=24
PROOF_FRAMES=[72,156,242,356,456,531,656,786,798,924,996,1110,1239,1387]
NAMES=['逐光','开关','刷束','拔出','扁轴','插口','转向','水柱落下','左右分流','余滴','对位','落座','点亮','UVOA 01']

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as src:
        for chunk in iter(lambda:src.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def require(test,reason):
    if not test:raise ValueError(reason)
def cut():
    spec=json.loads((HERE/'Cut.json').read_text(encoding='utf-8'))
    require(spec['project']=='UVOA 01' and spec['fps']==FPS and spec['frames']==1440 and spec['audio'] is False,'Timeline changed')
    rows=spec['edits']
    require(len(rows)==len(PROOF_FRAMES)==len(NAMES)==14,'Shot count')
    expected=1
    for i,row in enumerate(rows):
        first,last=row['first'],row['last']
        key=f'S{i+1:02d}'
        require(row['shot']==key and row['scene'].startswith(key+' '),'Scene '+key)
        require(first==expected and first<=row['proof']<=last and row['frames']==last-first+1,'Range '+key)
        require(row['middle']==(first+last)//2 and row['proof']==PROOF_FRAMES[i] and row['title']==NAMES[i],'Cross-check '+key)
        expected=last+1
    require(expected==1441,'Duration')
    data=json.dumps(spec,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode('utf-8')
    require(hashlib.sha256(data).hexdigest()==APPROVED_CUT,'Source cuts and approved camera timeline disagree')
    return rows
def seq(folder,shot,k):
    return folder/shot['shot']/('UVOA_%04d.png'%k)

def inspect_png(file,width,height,bits):
    require(file.is_file(),'Missing '+file.name+' in '+file.parent.name)
    buf=file.read_bytes()
    require(buf[:8]==b'\x89PNG\r\n\x1a\n','Signature '+file.name)
    require(struct.unpack('>IIBB',buf[16:26])==(width,height,bits,2),'Dimensions or bit depth '+file.name)
    p=8
    while p<len(buf):
        size=int.from_bytes(buf[p:p+4],'big')
        tp=buf[p+4:p+8]
        end=p+12+size
        require(end<=len(buf),'Truncated chunk in '+file.name)
        require((zlib.crc32(buf[p+4:end-4])&0xffffffff)==int.from_bytes(buf[end-4:end],'big'),'Invalid CRC in '+file.name)
        p=end
        if tp==b'IEND':break
    require(p==len(buf) and tp==b'IEND','Incomplete '+file.name)
    return hashlib.sha256(buf).hexdigest()

def inventory(folder,mode):
    w,h,b=(1280,720,16) if mode=='master' else (512,288,8)
    for edit in cut():
        expected=[seq(folder,edit,k) for k in range(edit['first'],edit['last']+1)]
        missing=[p for p in expected if not p.is_file()]
        require(not missing,'%s %s missing %d frames'%(mode,edit['shot'],len(missing)))
        require(sorted((folder/edit['shot']).glob('*.png'))==expected,'Unexpected PNG in '+edit['shot'])
        for frame,p in enumerate(expected,edit['first']):
            yield (edit['shot'],frame,p,inspect_png(p,w,h,b))

def run(args):
    return subprocess.check_output(args,stdin=subprocess.DEVNULL)

def video(path,count,size,distinct=False):
    data=json.loads(run(['ffprobe','-hide_banner','-v','error','-threads','1','-count_frames','-show_streams',
                 '-show_format','-of','json',str(path)]))
    require(len(data['streams'])==1,'Expected silent, single video stream')
    v=data['streams'][0]
    require(v['codec_name']=='h264' and v['pix_fmt']=='yuv420p','Unexpected format')
    require((v['width'],v['height'])==size,'Unexpected movie resolution')
    require(int(v['nb_read_frames'])==count,'Decoded count mismatch')
    require(Fraction(v['avg_frame_rate'])==FPS and Fraction(v['r_frame_rate'])==FPS,'Unexpected fps')
    duration=Fraction(v['time_base'])*int(v['duration_ts'])
    require(duration==Fraction(count,FPS) and int(v['start_pts'])==0,'Timestamp mismatch')
    require(v.get('color_space')=='bt709' and v.get('color_primaries')=='bt709' and
            v.get('color_transfer')=='bt709','Unexpected colour tags')
    stats=dict(filename=path.name,sha256=sha(path),frames=count,rate=FPS,duration=str(duration),dimensions=list(size),
               bytes=path.stat().st_size,video_only=True)
    if distinct:
        lines=run(['ffmpeg','-y','-hide_banner','-loglevel','error','-threads','1','-filter_threads','1',
             '-i',str(path),'-an','-threads','1','-f','framehash','-hash','sha256','pipe:1']).decode().splitlines()
        keys=[ln.split(',')[-1].strip() for ln in lines if ln and not ln.startswith('#')]
        require(len(keys)==count,'Decoder count mismatch')
        stats['unique_decoded']=len(set(keys))
        stats['adjacent_repeat_1based']=[i+1 for i in range(1,len(keys)) if keys[i]==keys[i-1]]
        require(not stats['adjacent_repeat_1based'],'Encoded hold detected')
    return stats

def encode(paths,dst,mode):
    # Pipe the exact source files in the order of Cut.json. No audio or in-between frames.
    require(mode in ['master','proxy','clip'],'Choose a generation mode')
    dst.parent.mkdir(exist_ok=True,parents=True)
    tmp=dst.with_name(dst.stem+'.working.mp4')
    require(not (dst.exists() or dst.is_symlink() or tmp.exists() or tmp.is_symlink()),'Output or temporary file exists, choose a fresh export: '+dst.name)
    ff=['ffmpeg','-n','-hide_banner','-loglevel','error','-threads','1',
        '-filter_threads','1','-f','image2pipe','-framerate','24','-vcodec','png','-i','pipe:0',
        '-map_metadata','-1','-an','-frames:v',str(len(paths)),'-fps_mode','passthrough',
        '-vf','format=gbrp16le,zscale=matrixin=gbr:primariesin=bt709:transferin=iec61966-2-1:rangein=full:matrix=bt709:primaries=bt709:transfer=bt709:range=limited:dither=ordered,format=yuv420p',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-c:v','libx264','-threads','1','-preset','medium',
        '-crf',{'clip':'25','proxy':'16','master':'14'}[mode],'-g','24','-keyint_min','1','-sc_threshold','0',
        '-movflags','+faststart','-video_track_timescale','24000']
    if mode=='clip':ff+=['-maxrate','950k','-bufsize','1900k']
    else:
        expression='+'.join('eq(n,%d)'%(edit['first']-1) for edit in cut())
        ff+=['-force_key_frames','expr:'+expression]
    ff+=[str(tmp)]
    with subprocess.Popen(ff,stdin=subprocess.PIPE) as job:
        for p in paths:
            job.stdin.write(p.read_bytes())
        job.stdin.close()
        require(job.wait()==0,'Video encode failed')
    out=video(tmp,len(paths),(1280,720) if mode=='master' else (512,288),mode!='clip')
    tmp.replace(dst)
    out['filename']=dst.name
    return out

def master(source=MASTER,dest=None):
    # Re-edits always go to a fresh folder outside the distribution.
    source=source.resolve()
    folder=ROOT/'07_output' if dest is None else dest.resolve()
    if dest is not None:
        require(not dest.is_symlink() and not folder.exists(),'Use a new, non-existing output directory')
        require(folder!=ROOT and ROOT not in folder.parents,'Keep re-edits outside the package')
        require(source not in folder.parents,'Keep video outside the rendered sequence')
    else:
        require(source==MASTER,'A custom source requires --dest')
    for name in ('delivery.json','UVOA_01_master.mp4','UVOA_01_master.working.mp4'):
        require(not (folder/name).exists() and not (folder/name).is_symlink(),'Original version present. Use master --dest ../uv-edited')
    jobs=list(inventory(source,'master'))
    require(len(jobs)==1440,'Missing master frames')
    if dest is not None:folder.mkdir(parents=True,exist_ok=False)
    movie=encode([row[2] for row in jobs],folder/'UVOA_01_master.mp4','master')
    with (folder/'delivery.json').open('x',encoding='utf-8') as fp:fp.write(json.dumps(movie,indent=2)+'\n')
    print(json.dumps(movie,indent=2))

def proxy(folder,dst):
    if folder==MASTER or MASTER in folder.parents:raise ValueError('Keep the review and production trees separate')
    jobs=list(inventory(folder,'proxy'))
    paths=[row[2] for row in jobs]
    require(len(set(row[3] for row in jobs))==1440,'Duplicate or absent proxy source')
    report=[encode(paths,dst/'UVOA_01_proxy.mp4','proxy')]
    for d in cut():
        report.append(encode(paths[d['first']-1:d['last']],dst/'Clips'/(d['shot']+'.mp4'),'clip'))
        print('Encoded',d['shot'])
    (dst/'Decoded.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    with (dst/'ProxyFrames.csv').open('w',newline='',encoding='utf-8') as data:
        w=csv.writer(data,lineterminator='\n')
        w.writerow(['shot','frame','source_png_sha256'])
        w.writerows((shot,k,hashcode) for shot,k,_,hashcode in jobs)
    print('Conformed all proxy files')


def boards(folder,dst):
    from PIL import Image,ImageDraw
    glyphs={
     '0':'111101101101111','1':'010110010010111','2':'111001111100111','3':'111001111001111',
     '4':'101101111001001','5':'111100111001111','6':'111100111101111','7':'111001010010010',
     '8':'111101111101111','9':'111101111001111','S':'111100111001111','F':'111100110100100',
     ' ':'000000000000000'}
    def stencil(canvas,x,y,s,fill,amount=3):
        for char in s:
            for n,flag in enumerate(glyphs[char]):
                if flag=='1':
                    l=x+(n%3)*amount;t=y+(n//3)*amount
                    canvas.rectangle((l,t,l+amount-1,t+amount-1),fill=fill)
            x+=4*amount
    board=dst/'Contact'
    board.mkdir(exist_ok=True,parents=True)
    cards=[]
    for d in cut():
        sheet=Image.new('RGB',(1572,354),'#062936')
        draw=ImageDraw.Draw(sheet)
        for i,fn in enumerate((d['first'],d['middle'],d['last'])):
            shot=seq(folder,d,fn)
            inspect_png(shot,512,288,8)
            l=12+518*i
            sheet.paste(Image.open(shot).convert('RGB'),(l,12))
            stencil(draw,l+3,319,d['shot'],'#f9f3e6')
            stencil(draw,l+66,319,'F'+str(fn).zfill(4),'#70e6ca')
            draw.ellipse((l+490,319,l+502,331),fill='#fa7947')
        sheet.save(board/(d['shot']+'.jpg'),quality=95,subsampling=0,optimize=True)
        cards.append(sheet)
    for a in range(2):
        page=Image.new('RGB',(1572,354*7),'#062936')
        for j,card in enumerate(cards[a*7:a*7+7]):page.paste(card,(0,j*354))
        page.save(board/('A.jpg' if a==0 else 'B.jpg'),quality=92,subsampling=0,optimize=True)
    print('Contact strips',len(cards))

def validate(folder):
    decoded=json.loads((folder/'Decoded.json').read_text(encoding='utf-8'))
    require(len(decoded)==15,'Expected 15 movies')
    table=cut()
    full=video(folder/'UVOA_01_proxy.mp4',1440,(512,288),True)
    require(full==decoded[0],'Proxy report mismatch')
    with open(folder/'ProxyFrames.csv',encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    require(len(rows)==1440 and len(set(row['source_png_sha256'] for row in rows))==1440,'Frame hash list incomplete')
    for i,item in enumerate(table,1):
        require(video(folder/'Clips'/(item['shot']+'.mp4'),item['frames'],(512,288))==decoded[i],'Clip report mismatch')
        require((folder/'Contact'/(item['shot']+'.jpg')).is_file(),'Missing contacts')
        for k in range(item['first'],item['last']+1):
            r=rows[k-1]
            require(r['shot']==item['shot'] and int(r['frame'])==k,'Hash order')
        for k in [item['first'],item['middle'],item['last']]:
            value=inspect_png(seq(folder/'Match',item,k),512,288,8)
            require(value==rows[k-1]['source_png_sha256'],'Source and independent render differ at '+str(k))
        inspect_png(seq(folder/'Proof',item,item['proof']),1280,720,16)
    print('Verified: 14 cuts, 1440 decoded frames, 42 matching rerenders, 14 RGB16 samples.')

def core_check():
    """Require a complete, verified core. Never count omitted frames as checked."""
    from assemble import volumes,hashes
    m=json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))
    require(m['stage']=='master' and m['frames']==1440,'Wrong build')
    table=volumes()
    filemap=hashes()
    expected={'04_render/%s/UVOA_%04d.png'%(v['shot'],i) for v in table for i in range(v['first'],v['last']+1)}
    require(len(expected)==1440 and expected<=set(filemap),'Incomplete sequence hashes')
    require(m['files_including_index']==len(filemap)+1,'Wrong file count')
    checked=0
    for name,h in filemap.items():
        if name in expected:continue
        p=(ROOT/name)
        require(ROOT in p.resolve().parents and p.is_file() and not p.is_symlink() and sha(p)==h,'Missing or changed core file '+name)
        checked+=1
    require(m['master']['sha256']==filemap['07_output/UVOA_01_master.mp4'],'Wrong master')
    require((ROOT/'04_render/VolumeHashes.sha256').read_text(encoding='utf-8')==''.join(v['sha256']+'  '+v['name']+'\n' for v in table),'Volume list')
    print('Verified',checked,'core file digests. 1440 frame hashes listed but images not checked here. Run check after assembly.')

def checklist():
    report=json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))
    require(report['fps']==24 and report['frames']==1440,'Manifest timing')
    require((ROOT/'shotlist.csv').is_file(),'Missing shotlist')
    ledger=(ROOT/'Checksums.sha256').read_text(encoding='utf-8').splitlines()
    names=set()
    for item in ledger:
        digest,name=item.split('  ',1)
        path=(ROOT/name).resolve()
        require(ROOT in path.parents and path.is_file() and name not in names,'Unsafe path or missing file')
        require(sha(path)==digest,'Wrong hash: '+name)
        names.add(name)
    require(report['files_including_index']==len(names)+1,'File count')
    print('Verified shipment hashes',len(names))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='UVOA | 24 fps silent conform')
    parser.add_argument('command',choices=['master','proxy','boards','validate','check','check-core','inspect-master'])
    parser.add_argument('--source',type=Path)
    parser.add_argument('--dest',type=Path)
    args=parser.parse_args()
    if args.command=='master':master(args.source or MASTER,args.dest)
    if args.command=='inspect-master':
        folder=args.dest.resolve() if args.dest else ROOT/'07_output'
        movie=folder/'UVOA_01_master.mp4'
        result=json.loads((folder/'delivery.json').read_text(encoding='utf-8'))
        require(result['filename']==movie.name and result['sha256']==sha(movie),'Film does not match the export report')
        print('Inspected',len(list(inventory(args.source.resolve() if args.source else MASTER,'master'))),'master frames')
        print(video(movie,1440,(1280,720),True))
    if args.command=='check':checklist()
    if args.command=='check-core':core_check()
    if args.command=='validate':validate(PREVIEW if args.dest is None else args.dest.resolve())
    if args.command in ['proxy','boards']:
        require(args.source is not None and args.dest is not None,'Supply a source and a new review destination')
        target=args.dest.resolve()
        require(not (target==MASTER or MASTER in target.parents or target==ROOT/'07_output'),'Keep review files separate')
        if args.command=='proxy':proxy(args.source.resolve(),target)
        else:boards(args.source.resolve(),target)


"""Index a clean working copy. The preview build cannot certify a master."""
from delivery import *
import fnmatch,zipfile

def project_paths():
    for entry in sorted(ROOT.rglob('*')):
        rel=entry.relative_to(ROOT)
        if any(q in ('.git','__pycache__','.DS_Store','Thumbs.db') for q in rel.parts):continue
        require(not entry.is_symlink(),'Do not ship symbolic links')
        if not entry.is_file():continue
        require(not any(fnmatch.fnmatch(entry.name,p) for p in ('*.bak','*.log','*.blend[0-9]*','*.tmp','*.pyc','*.zip')),'Unexpected working file: '+entry.name)
        yield rel.as_posix(),entry

def collect(mode):
    require(mode in ['candidate','master'],'Unknown stage')
    validate(PREVIEW)
    for folder in ['01_project','02_assets','03_cache','04_render','05_edit','06_audio','07_output','08_preview','rights']:
        require((ROOT/folder).is_dir(),'Missing folder '+folder)
    required=['01_project/UVOA.blend','03_cache/Bath/Rinse.blend','03_cache/TuftMode.csv',
              '03_cache/Surface/surface.csv','05_edit/Cut.json','08_preview/UVOA-01.html',
              '08_preview/NativeAudit.json','08_preview/Contact/A.jpg','08_preview/Contact/B.jpg',
              '02_assets/Controls.csv','02_assets/CameraPath.csv','08_preview/NativeFrames.json',
              '05_edit/native.py','05_edit/readback.py','05_edit/Workflow.md',
              'rights/Creation.md','rights/BOM.csv','rights/Attachment.md','rights/Provenance.md']
    for name in required:require((ROOT/name).is_file(),'Missing '+name)
    shots=cut()
    if mode=='master':
        from readback import check
        check()
        camera=json.loads((ROOT/'08_preview/NativeFrames.json').read_text(encoding='utf-8'))
        require(camera['project_sha256']==sha(ROOT/'01_project/UVOA.blend'),'Wrong reference project')
        require(camera['application']=='Blender 5.2.6 LTS' and camera['native_command_line'] and
                not camera['edited'] and not camera['automatic_scripts'],'Reference render conditions')
        wanted={e[k] for e in shots for k in ['first','middle','last','proof']}|{432,769,1020}
        require([a['frame'] for a in camera['frames']]==sorted(wanted) and camera['identical_count']==len(wanted)==56,'Reference selections')
        for e in shots:
            matches=[r for r in camera['frames'] if r['shot']==e['shot']]
            require(len(matches)==4,'Four independent renders per shot')
            for row in matches:
                i=row['frame']
                require(e['first']<=i<=e['last'] and row['identical'] and row['sha256']==sha(seq(MASTER,e,i)),'Render discrepancy')
    native=json.loads((PREVIEW/'NativeAudit.json').read_text(encoding='utf-8'))
    require(native['camera_frames']==1440 and native['liquid_frames']==252 and native['bend_values']==69120,'Native audit missing')
    for frame in range(1,253):
        for path in ['data/pVel_%04d.uni','data/vel_%04d.uni','data/pp_%04d.uni','config/config_%04d.uni','mesh/fluid_mesh_%04d.bobj.gz']:
            require((ROOT/'03_cache'/'Bath'/'bath'/(path%frame)).is_file(),'Native cache missing '+str(frame))
    for c in json.loads((ROOT/'03_cache'/'Surface'/'clips.json').read_text(encoding='utf-8')):
        require(sha(ROOT/'03_cache'/'Surface'/c['file'])==c['sha256'],'Surface mismatch')
    output=None
    if mode=='master':
        jobs=list(inventory(MASTER,'master'))
        require(len(jobs)==1440,'Master requires a complete 16-bit image tree')
        output=video(ROOT/'07_output'/'UVOA_01_master.mp4',1440,(1280,720),True)
    else:
        require(not list(MASTER.rglob('*.png')) and not list((ROOT/'07_output').rglob('*.mp4')),'Do not mix stages')
    with open(ROOT/'shotlist.csv','w',newline='',encoding='utf8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['shot','scene','title','start','mid','end','frames','fps','seconds',
              'camera','simulation','first_mid_last','clip','rgb16','master_pattern','master_included'])
        for i,d in enumerate(shots,1):
            n=d['shot']
            writer.writerow([n,d['scene'],d['title'],d['first'],d['middle'],d['last'],d['frames'],FPS,
                 '%.3f'%(d['frames']/24),'Camera %02d'%i,
                 'TuftMode + FLIP' if 8<=i<=10 else 'TuftMode',
                 '08_preview/Contact/'+n+'.jpg','08_preview/Clips/'+n+'.mp4',
                 seq(PREVIEW/'Proof',d,d['proof']).relative_to(ROOT).as_posix(),
                 '04_render/'+n+'/UVOA_####.png',int(mode=='master')])
    files=dict(project_paths())
    ledger=ROOT/'Checksums.sha256'
    count=len(set(files.keys())|{'manifest.json',ledger.name})
    manifest=dict(project='UVOA 01',title='一束清流',version='1.0.0',format='electric toothbrush / product spot',
      stage=mode,approval='not asserted',frames=1440,fps=24,seconds=60.00,first=1,last=1440,shots=14,
      author='PaperKiteLab',production='Original concept product with generative AI assistance',
      blender='5.2.6 LTS',project_file='01_project/UVOA.blend',scenes=shots,
      render=dict(resolution=[1280,720],format='PNG RGB16',samples=20,backend='Cycles CPU',
                display='sRGB',view='Khronos PBR Neutral',look='None',exposure=0.,gamma=1.,
                output='//../04_render/Snn/UVOA_####.png',sequence_included=mode=='master'),
      simulation=dict(native='03_cache/Bath/Rinse.blend',native_bake='03_cache/Bath/bath',
           native_frames=[1,252],film_frames=[697,948],surface='03_cache/Surface/clips.json',
           bending='03_cache/TuftMode.csv',verification='08_preview/NativeAudit.json',
           model='One shared 24-joint response bake. FLIP surface in S08, S09, S10 only.'),
      source_map=dict(controls='02_assets/Controls.csv',cameras='02_assets/CameraPath.csv',
           renderer='05_edit/native.py',requires_in_app_python=False,table_check='05_edit/readback.py',
           camera_proofs='08_preview/NativeFrames.json',camera_proofs_matched=56,
           workflow='05_edit/Workflow.md',scope='Editable native files, caches, source footage, editorial source and standalone utilities. No production plugins bundled or required.'),
      edit='05_edit/Cut.json',post='Straight cut using 05_edit/delivery.py and external FFmpeg 6.0',
      audio='Silent',master=output,master_path='07_output/UVOA_01_master.mp4' if output else None,
      preview=dict(path='08_preview/UVOA-01.html',video='08_preview/UVOA_01_proxy.mp4',rendered_frames=1440,
          resolution=[512,288],samples=6,stills='08_preview/Proof',matched='08_preview/Match',
          contacts='08_preview/Contact',cuts='08_preview/Clips',sample_count=14,match_count=42),
      rights=dict(chain='rights/Creation.md',inventory='rights/BOM.csv',evidence='rights/Provenance.md',
          attachment='rights/Attachment.md',condition='Use and transfer limited to the agreed transaction. No signatures represented.'),
      files_including_index=count,hash_list='Checksums.sha256',hash_scheme='SHA-256 for every listed regular file except the index itself')
    if mode=='master':
        manifest['distribution']={'type':'git_core_plus_fourteen_frame_volumes','index':'04_render/Volumes.json',
            'volume_hashes':'04_render/VolumeHashes.sha256','core_files':count-1440,'sequence_files':1440,
            'instructions':'04_render/Readme.md','assembly':'05_edit/assemble.py','media_report':'07_output/Inspection.json'}
        report=json.loads((ROOT/'07_output'/'Inspection.json').read_text(encoding='utf-8'))
        require(report['movie']==output and report['content_compared']==1440 and len(report['shots'])==14,'Independent decode check')
    (ROOT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with ledger.open('w',encoding='utf8',newline='') as data:
        for name,f in project_paths():
            if name!=ledger.name:data.write(sha(f)+'  '+name+'\n')
    checklist()
    if mode=='master':core_check()

def package(dst):
    require(ROOT not in dst.parents and not dst.exists() and dst.suffix=='.zip','Choose a new ZIP outside the working tree')
    checklist()
    files=dict(project_paths())
    expected={line.split('  ',1)[1] for line in (ROOT/'Checksums.sha256').read_text(encoding='utf-8').splitlines()}|{'Checksums.sha256'}
    require(set(files)==expected,'File tree changed since sealing')
    dst.parent.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(dst,'x',allowZip64=True,compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,f in files.items():
            kind=zipfile.ZIP_STORED if f.suffix in ['.mp4','.jpg','.png','.gz','.uni'] else zipfile.ZIP_DEFLATED
            z.write(f,'UVOA-01/'+name,compress_type=kind)
    with zipfile.ZipFile(dst) as z:require(z.testzip() is None,'Archive CRC mismatch')
    print(dst.name,sha(dst))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('what',choices=['candidate','master','pack'])
    p.add_argument('archive',type=Path,nargs='?')
    opts=p.parse_args()
    if opts.what=='pack':
        require(opts.archive is not None,'Specify a fresh archive name')
        package(opts.archive.resolve())
    else:collect(opts.what)


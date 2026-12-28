"""Check exported measurements and editorial timing without loading a 3D application.
For the .blend itself, reopen a scene or render it using native.py.
"""
from pathlib import Path
from collections import Counter
import csv, json, math
from delivery import cut, require, sha, ROOT

def rows(p):
    with p.open(newline='',encoding='utf8') as f:
        return list(csv.DictReader(f))

def check(root=ROOT):
    inventory=rows(root/'02_assets/Controls.csv')
    objects={o['object']:o for o in inventory}
    require(len(objects)==len(inventory)==104, 'Object count')
    require(Counter(o['type'] for o in inventory)=={'MESH':81,'CAMERA':14,'EMPTY':8,'ARMATURE':1},'Object types')
    for o in inventory:
        require(not o['parent'] or o['parent'] in objects,'Missing parent')
    require(objects['888 tapered strands | three rings + core']['modifiers']=='ARMATURE','Bristle binding')
    require(objects['FLEX | calibrated tips']['type']=='ARMATURE','Skeletal control')
    require(sum(o['modifiers']=='MESH_SEQUENCE_CACHE / SUBSURF'for o in inventory)==7,'Surface readers')
    brushes=rows(root/'02_assets/Tufts.csv')
    require([o['id'] for o in brushes]==['Tuft %02d'%n for n in range(1,25)],'Tufts')
    require(all(int(o['filaments'])==37 for o in brushes),'Strand count')
    cams=rows(root/'02_assets/CameraPath.csv')
    bends=rows(root/'03_cache/TuftMode.csv')
    liquid=rows(root/'03_cache/Surface/surface.csv')
    native=json.loads((root/'08_preview/NativeAudit.json').read_text(encoding='utf8'))
    require(len(cams)==len(bends)==native['camera_frames']==1440 and len(liquid)==native['liquid_frames']==252,'Frame count')
    strips=json.loads((root/'03_cache/Surface/clips.json').read_text(encoding='utf8'))
    require(len(strips)==7,'Strip count')
    for i,s in enumerate(strips):
        a,z=i*36+1,(i+1)*36
        name='Jet_%03d-%03d.abc'%(a,z)
        require((s['first'],s['last'],s['file'])==(a,z,name),'Cache timing')
        require(sha(root/'03_cache/Surface'/name)==s['sha256'],'Cache content')
    peak=0.
    positions=[]
    sampled=0
    for shot in cut():
        seen=set()
        k=shot['shot']
        cam='Camera '+k[1:]
        require(objects[cam]['action'] and objects[cam]['scene_ids']==k,'Camera animation')
        for frame in range(shot['first'],shot['last']+1):
            a,b=cams[frame-1],bends[frame-1]
            require((int(a['global_frame']),a['shot'],a['camera'],int(b['frame']))==(frame,k,cam,frame),'Wrong row')
            pose=tuple(float(a['world_'+coord+'_mm']) for coord in 'xyz')
            q=[float(a['rotation_'+axis])for axis in 'wxyz']
            require(all(math.isfinite(v) for v in pose+tuple(q)) and math.isclose(sum(v*v for v in q),1.,abs_tol=1e-6),'Camera rotation')
            require(pose not in seen and 0<float(a['lens_mm'])<=1000,'Static or invalid camera')
            seen.add(pose)
            positions.append(float(b['gap_z_mm']))
            require(positions[-1]>=-.0001 and all(math.isfinite(float(t))for t in b.values()),'Invalid assembly motion')
            for n in range(1,25):
                require(0<=float(b['B%02d_wet_load'%n])<=1,'Invalid load')
                for axis in 'xz':
                    peak=max(peak,abs(float(b['B%02d_r%s_rad'%(n,axis)])))
                    sampled+=1
            if 697<=frame<=948:
                c=liquid[frame-697]
                require(int(a['cache_frame'])==int(c['bake_frame'])==frame-696 and int(c['scene_frame'])==frame,'Incorrect liquid timing')
            else:
                require(a['cache_frame']=='','Unexpected liquid')
    require(sampled==native['bend_values']==69120 and abs(math.degrees(peak)-native['max_bend_deg'])<.00001,'Tuft record')
    require(sum(int(r['vertices'])for r in liquid)==native['liquid_vertices'],'Liquid topology count')
    for x,y,d in [(289,408,1),(1045,1164,-1)]:
        require(all(d*(positions[t]-positions[t-1])>=-.0001 for t in range(x,y)),'Reversed stroke')
    for f,w in [(356,16.63126),(1045,27.),(1110,6.21045),(1136,0.)]:
        require(abs(positions[f-1]-w)<.0001,'Shoulder position at frame '+str(f))
    print('104 objects | 14 animated cameras | 1440 poses | 252 liquid frames | 69120 tuft values')
    print('Shoulder gap at F356, F1110 and F1136 (mm):',*[round(positions[f-1],5) for f in (356,1110,1136)])
    print('Peak single-axis bend (degrees):',round(math.degrees(peak),5))

if __name__=='__main__':
    check()

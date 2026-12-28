"""Assemble a self-contained offline screener. Requires Pillow for still exports."""
from delivery import *
from PIL import Image
import base64
def pack(kind,buf):
    return 'data:'+kind+';base64,'+base64.b64encode(buf).decode('ascii')

def photo(p,small):
    img=Image.open(p).convert('RGB')
    buf=io.BytesIO()
    if small:img.thumbnail((170,96),Image.Resampling.LANCZOS)
    img.save(buf,'JPEG',optimize=True,subsampling=0,quality=89 if small else 95)
    return pack('image/jpeg',buf.getvalue())

def build(folder,out,hd=False):
    film=ROOT/'07_output/UVOA_01_master.mp4' if hd else folder/'UVOA_01_proxy.mp4'
    video(film,1440,(1280,720) if hd else (512,288))
    edits=cut()
    for d in edits:
        source=seq(folder/'Proof',d,d['proof'])
        inspect_png(source,1280,720,16)
        d['photo']=photo(source,False)
        d['thumbnail']=photo(source,True)
    js=json.dumps(edits,ensure_ascii=False,separators=(',',':'))
    doc=(HERE/'Screen.template').read_text(encoding='utf-8').replace('@@CLIPS@@',js)
    if hd:
        doc=(doc.replace('全长低分辨率审片','全长正式成片')
             .replace('512 × 288','1280 × 720').replace('离线审片 · 静音','正式成片 · 静音')
             .replace('视频是 1,440 帧审片版。','视频内嵌全部 1,440 帧正式成片。'))
    doc=doc.replace('@@VIDEO@@',pack('video/mp4',film.read_bytes()))
    other=folder/'UVOA_01_compat.webm'
    if other.exists() and not hd:
        doc=doc.replace('@@OTHER@@','<source type="video/webm" src="'+pack('video/webm',other.read_bytes())+'">')
    else:doc=doc.replace('@@OTHER@@','')
    out.write_text(doc,encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--master-out',type=Path,help='optional self-contained full-resolution screening page')
    args=p.parse_args()
    if args.master_out:
        require(not args.master_out.exists() and args.master_out.suffix.lower()=='.html','Use a new HTML filename')
        build(PREVIEW,args.master_out,True)
    else:build(PREVIEW,PREVIEW/'UVOA-01.html')


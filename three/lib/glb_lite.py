# Уменьшить текстуры в GLB: python -X utf8 -I lib/glb_lite.py in.glb out.glb [макс=2048]
import sys,json,struct,io
from PIL import Image
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; d=json.loads(b[20:20+n]); B=b[20+n+8:]; mx=int(sys.argv[3]) if len(sys.argv)>3 else 2048
img={im['bufferView']:im for im in d['images']}; out=bytearray(); a0=0
for i,v in enumerate(d['bufferViews']):
    x=B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
    if i in img:
        im=Image.open(io.BytesIO(x)); s0=im.size; a=im.mode in('RGBA','LA','P'); im=im.convert('RGBA' if a else 'RGB'); al=a and im.getchannel('A').getextrema()[0]<250
        if max(im.size)>mx: im=im.resize([max(1,s*mx//max(im.size)) for s in im.size],Image.LANCZOS)
        o=io.BytesIO(); (im.save(o,'PNG') if al else im.convert('RGB').save(o,'JPEG',quality=93,subsampling=0)); img[i]['mimeType']='image/png' if al else 'image/jpeg'; print(i,s0,'->',im.size,'PNG' if al else 'JPG',len(x)//1024,'->',len(o.getvalue())//1024,'КБ'); x=o.getvalue()
    while len(out)%4: out.append(0)
    v['byteOffset']=len(out); v['byteLength']=len(x); out+=x
while len(out)%4: out.append(0)
d['buffers']=[{'byteLength':len(out)}]; j=json.dumps(d,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
open(sys.argv[2],'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(out))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(out),0x004E4942)+bytes(out))

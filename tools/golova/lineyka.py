# Голова с линейкой: спереди и сбоку, сантиметры вниз от макушки. python -X utf8 lineyka.py out.png модель.glb ...
import sys,os,numpy as np,open3d as o3d
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from golovy import verts
W=520; rows=[]
for f in sys.argv[2:]:
    P,I,j=verts(f); top=P[:,1].max(); k=.27/(top-P[:,1].min()) if '#' in f else 1.9/(top-P[:,1].min()); P=P*k; top*=k; c=P[(P[:,1]>top-.12)].mean(0); s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(P.astype('f4')),o3d.core.Tensor(I.astype('u4'))); S=.17; C=np.array([0,top-.155,c[2]]); row=[]
    for a in (0,90):
        a=np.radians(a); v=np.array([np.sin(a),0,np.cos(a)]); r=np.array([np.cos(a),0,-np.sin(a)]); g=(np.arange(W)+.5)/W*2-1; x,y=np.meshgrid(g,-g); O=C+(x[...,None]*r+y[...,None]*np.array([0,1,0]))*S+v; q=s.cast_rays(o3d.core.Tensor(np.concatenate([O,np.broadcast_to(-v,O.shape)],-1).astype('f4'))); n=q['primitive_normals'].numpy(); hit=np.isfinite(q['t_hit'].numpy()); n=np.where((n@v<0)[...,None],-n,n); L=-.45*r+np.array([0,.8,0])+.5*v; L/=np.linalg.norm(L); im=np.full((W,W,3),60.); im[hit]=(228*(.25+.8*np.clip(n@L,0,1))[hit])[:,None]; M=Image.fromarray(im.clip(0,255).astype('u1')); d=ImageDraw.Draw(M)
        for cm in range(0,32): Y=(1-(top-cm/100-C[1])/S)/2*W; d.line([(0,Y),(W if cm%5==0 else 16,Y)],fill=(255,190,60) if cm%5==0 else (150,170,255)); cm%2==0 and d.text((18,Y-6),str(cm),fill=(255,230,150))
        for cm in range(-8,9,2): X=(cm/100/S+1)/2*W; d.line([(X,W-10),(X,W)],fill=(150,170,255)); d.text((X-5,W-24),str(cm),fill=(255,230,150))
        row.append(np.asarray(M))
    rows.append(np.concatenate(row,1)); print(f,'масштаб',round(k,4),'z головы',round(float(c[2]),3))
Image.fromarray(np.concatenate([np.concatenate(rows[i:i+2],1) for i in range(0,len(rows),2)],0)).save(sys.argv[1])

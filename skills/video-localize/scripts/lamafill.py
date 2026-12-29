"""Быстрое стирание вшитых подписей LaMa (big-lama, Apache-2.0): по кадру, полоса вокруг маски, ~0.05 с/кадр на RTX 5050.
Мерцание фона под стёртым текстом закрывает русская подпись, которая встаёт на то же место."""
import os,cv2,numpy as np
import capfill
_M=None
def _model():
    global _M
    if _M is None:
        import torch
        _M=torch.jit.load(os.path.expanduser('~/.cache/torch/hub/checkpoints/big-lama.pt'),map_location='cpu').cuda().eval()
    return _M
def fill(i,f):
    if not capfill.B.get(i): return f
    M=capfill.capmask(i,f)
    if not M.any(): return f
    import torch
    Hf,Wf=f.shape[:2]
    M=cv2.dilate(M,np.ones((5,5),np.uint8))
    ys=np.where(M.any(1))[0]; y0=max(0,ys.min()-48); y1=min(Hf,ys.max()+49)
    h=(y1-y0+7)//8*8; y0=max(0,min(y0,Hf-h)); y1=y0+h
    img=f[y0:y1]; m=M[y0:y1]
    x=torch.from_numpy(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)).float().permute(2,0,1)[None].cuda()/255
    k=torch.from_numpy((m>0).astype(np.float32))[None,None].cuda()
    with torch.inference_mode(): o=_model()(x,k)
    o=cv2.cvtColor((o[0].permute(1,2,0).clamp(0,1).cpu().numpy()*255).astype(np.uint8),cv2.COLOR_RGB2BGR)[:h,:Wf]
    a=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),1.2)[...,None]
    out=f.copy(); out[y0:y1]=np.clip(img*(1-a)+o*a,0,255).astype(np.uint8)
    return out

import json,glob,datetime as D,sys
now=D.date(2026,12,25)
for ch in ['miko','uca89','toi','koki','zaz','smart']:
    R=[json.load(open(f,encoding='utf8')) for f in glob.glob(f'meta/{ch}.*.json')]
    R=[r for r in R if r]; R.sort(key=lambda d:d['upload_date'])
    V=sorted([r.get('view_count') or 0 for r in R])
    print(f"\n### {ch} {R[-1].get('channel')} подписчиков {R[-1].get('channel_follower_count')} роликов {len(R)} сумма {sum(V)/1e6:.2f} млн медиана {V[len(V)//2]/1e3:.0f}к")
    for d in R:
        if ch=='miko' and '-a' not in sys.argv: continue
        n=max(1,(now-D.datetime.strptime(d['upload_date'],'%Y%m%d').date()).days); v=d.get('view_count') or 0
        print(d['id'],d['upload_date'][2:],f"{d['duration']//60}:{d['duration']%60:02d}",f"{v/1e3:.0f}к",f"{v/n/1e3:.1f}к/д",'лайк%',round(100*(d.get('like_count') or 0)/max(1,v),1),'ком',d.get('comment_count'),'H' if d.get('heatmap') else '-','гл',len(d.get('chapters') or []),d.get('language'),f"{d.get('width')}x{d.get('height')}@{d.get('fps')}",d['title'][:80])

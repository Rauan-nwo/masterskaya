import json,glob,datetime as D
R=[]
for f in glob.glob('meta/*.json'):
    d=json.load(open(f,encoding='utf8')); R.append(d)
R.sort(key=lambda d:d['upload_date']); now=D.date(2026,12,25)
print('подписчиков',R[-1].get('channel_follower_count'),'сумма',sum(d['view_count'] or 0 for d in R)/1e6)
for d in R:
    u=D.datetime.strptime(d['upload_date'],'%Y%m%d').date(); n=max(1,(now-u).days); h=d.get('heatmap') or []
    print(d['id'],u,f"{d['duration']//60}:{d['duration']%60:02d}",f"{(d['view_count'] or 0)/1e3:.0f}к",f"{(d['view_count'] or 0)/n/1e3:.1f}к/день",'лайк%',round(100*(d.get('like_count') or 0)/max(1,d['view_count'] or 1),1),'комм',d.get('comment_count'),'heat',len(h),'гл',len(d.get('chapters') or []),d['title'][:62])

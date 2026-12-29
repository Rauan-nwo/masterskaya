import json,glob,re,collections
for f in glob.glob('com/*.info.json'):
    d=json.load(open(f,encoding='utf8')); C=[c for c in d.get('comments') or [] if c.get('parent')=='root']
    print('\n##',d['id'],d['title'][:60],'всего',d.get('comment_count'),'взято',len(C)); C.sort(key=lambda c:-(c.get('like_count') or 0))
    for c in C[:22]: print('  ',c.get('like_count'),'|',re.sub(r'\s+',' ',c['text'])[:190])

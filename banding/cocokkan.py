import json,glob,shapely as sh
a=[f for path in glob.glob('foot/*.json') for f in json.load(open(path))['features']]
a=list({f['id']:f for f in a}.values());tree=sh.STRtree([sh.geometry.shape(f['geometry']) for f in a])
r={i:[a[j]['properties'] for j in tree.query(sh.Point(x,y),predicate='intersects')] for i,x,y,*_ in json.load(open('blok.json'))+[json.load(open('kandidat.json'))[int(t.split()[0])] for t in open('piksel.txt')]}
print(len(a),len(r),sum(not v for v in r.values()),max(map(len,r.values())));json.dump(r,open('jejak.json','w'))

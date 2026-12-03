import tempfile
import math,json,random,collections,os,subprocess,concurrent.futures as cf
from pathlib import Path
from PIL import Image,ImageDraw
from io import BytesIO
N=256*2**18
def pix(x,y):return (x+180)/360*N,(1-math.asinh(math.tan(math.radians(y)))/math.pi)*N/2
def ll(x,y):return x/N*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y/N))))
def tile(x,y):return f'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/{int(y//256)}/{int(x//256)}'
def fetch(z):
 i,x,y=z;f=Path(tempfile.gettempdir())/'geosig_img'/(i+'.jpg')
 if f.exists():return
 for _ in range(2):
  try:
   a=BytesIO(subprocess.check_output(["curl","-fsSL","--max-time","20",tile(x,y)]));a.content=a.getvalue();im=Image.open(BytesIO(a.content));im.load();f.write_bytes(a.content);return
  except Exception as e:pass
def sheet(data,cover=False):
 (Path(tempfile.gettempdir())/'geosig_img').mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(12) as ex:list(ex.map(fetch,[(i,*pix(x,y)) for i,x,y,*_ in data]))
 for j in range(0,len(data),25):
  out=Image.new('RGB',(750,825))
  for m,(i,x,y,*_) in enumerate(data[j:j+25]):
   f=Path(tempfile.gettempdir())/'geosig_img'/(i+'.jpg')
   if not f.exists():continue
   a,b=[v%256 for v in pix(x,y)];im=Image.open(f).convert('RGB').crop((int(a)-75,int(b)-75,int(a)+75,int(b)+75));d=ImageDraw.Draw(im)
   if cover:d.rectangle((51,51,99,99),outline='yellow')
   else:
    for k in range(-40,41,10):
     for h in range(-40,41,10):d.point((75+k,75+h),fill='cyan')
    for v in [25,115]:d.line((75,v,75,v+10),fill='yellow');d.line((v,75,v+10,75),fill='yellow')
   X=m%5*150;Y=m//5*165;out.paste(im,(X,Y));ImageDraw.Draw(out).text((X,Y+150),i)
  out.save(Path(tempfile.gettempdir())/(data[0][0][0]+str(j)+'.jpg'),quality=95)
if __name__=='__main__':
 nodes=collections.defaultdict(set);ids=collections.defaultdict(set)
 for f in json.load(open('../data/jalan.geojson'))['features']:
  p=f['properties'];g=f['geometry']
  if p['highway'] not in 'primary secondary tertiary residential unclassified trunk'.split():continue
  for line in ([g['coordinates']] if g['type']=='LineString' else g['coordinates']):
   for a,b in zip(line,line[1:]):
    for v,w in [(a,b),(b,a)]:nodes[tuple(v)].add(tuple(w));ids[tuple(v)].add(p['osm_id'])
 rng=random.Random(47);s=collections.defaultdict(list)
 for v,n in nodes.items():
  x,y=v
  if len(n)<3 or min(min(k%256,256-k%256) for k in pix(x,y))<70:continue
  s[(int((x-98.25)/.055),int((y-3.03)/.055))].append(v)
 for a in s.values():rng.shuffle(a)
 data=[]
 for j in range(50):
  for k,a in sorted(s.items()):
   if len(a)>j:
    v=a[j];data.append(['P%03d'%len(data),*v,str(k),'|'.join(sorted(ids[v]))])
 data=data[:100];json.dump(data,open('kandidat.json','w'));sheet(data)

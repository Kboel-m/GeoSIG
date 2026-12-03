from pathlib import Path
Path('foot').mkdir(exist_ok=True)
import json,subprocess
url='https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/10/query?geometry=98.25,3.03,98.53,3.31&geometryType=esriGeometryEnvelope&inSR=4326&outSR=4326&outFields=OBJECTID,SRC_DATE,SRC_RES,SRC_ACC,NICE_DESC&returnGeometry=true&f=geojson'
for n in range(30):
 f='foot/'+str(n)+'.json';subprocess.run(['curl','--retry','2','-fsSL','--max-time','75',url+'&orderByFields=OBJECTID&resultOffset='+str(n*100)+'&resultRecordCount=100','-o',f],check=True);a=json.load(open(f));print(n,len(a.get('features',[])),a.get('error'),flush=True)
 if not a.get('exceededTransferLimit'):break

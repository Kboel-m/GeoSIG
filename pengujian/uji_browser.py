from playwright.sync_api import sync_playwright
from pathlib import Path
import threading,http.server,os,json
os.chdir(Path(__file__).resolve().parents[1])
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start()
log=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN'))
 for scheme,root in [('http','http://127.0.0.1:%s/'%srv.server_port),('file',Path.cwd().as_uri()+'/')]:
  for width in [375,1366]:
   p=b.new_page(viewport={'width':width,'height':812 if width==375 else 900},reduced_motion='reduce')
   p.set_default_timeout(4000);err=[]
   p.on('pageerror',lambda e:err.append(str(e)));p.on('console',lambda e:err.append(e.text[:180]) if e.type=='error' else None)
   for f in sorted(Path('.').glob('*.html')):
    err.clear();p.goto(root+f.name);p.wait_for_timeout(160);detail=''
    try:
     if f.stem=='peta-atlas':
      p.wait_for_selector('#rows tr',state='attached');assert p.locator('#rows tr').count()==34
      p.locator('#measure-distance').click();p.locator('#measure-add').click();p.locator('#map').evaluate("e=>e.focus()");p.keyboard.press('ArrowRight');p.wait_for_timeout(400);p.locator('#measure-add').click();detail=p.locator('#measure-output').inner_text();p.locator('#measure-clear').click()
      if not p.locator('#search').is_visible():p.locator('#open').click()
      p.fill('#search','Sukandebi');p.locator('#list button').first.click();detail+=p.locator('#detail').text_content()[:35]
     if f.stem=='kualitas':
      for k in ['res','cm','ellipse']:p.locator('#'+k+'-calc').click();detail+=p.locator('#'+k+'-out').inner_text()[:50]
     if f.stem=='akademik':
      for k,n in [('esai2',9),('kasus',2),('esai1',9)]:
       p.locator('#tab-'+k).click();assert p.locator('#'+k+' .answer:visible').count()==n
     if f.stem=='citra':
      assert p.locator('#pick option').count()==151
      for k in ['P000','L001','']:p.select_option('#pick',k);detail+=p.locator('#readout').inner_text()[:30]
      p.evaluate('window.scrollTo(0,0)');p.wait_for_timeout(250)
      if scheme=='http':p.screenshot(path='pengujian/Citra_'+str(width)+'.png')
    except Exception as e:err.append(str(e)[:200])
    overflow=p.evaluate('document.documentElement.scrollWidth-innerWidth')
    row=[scheme,width,f.name,overflow,' | '.join(err),detail];log.append(row);print(row,flush=True)
   p.close()
 b.close()
import csv
with open('pengujian/hasil_browser.csv','w',newline='',encoding='utf-8-sig') as h:csv.writer(h).writerows([['mode','lebar_px','halaman','luapan_px','kesalahan','interaksi'],*log])

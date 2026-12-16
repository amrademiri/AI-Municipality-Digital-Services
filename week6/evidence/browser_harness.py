import sys, threading, urllib.request, urllib.error, json
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'code'));import app
srv=ThreadingHTTPServer(('127.0.0.1',0),app.Handler); threading.Thread(target=srv.serve_forever,daemon=True).start(); base=f'http://127.0.0.1:{srv.server_port}'
logs=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1240,'height':850});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def bridge(path,opts):
  try:
   q=urllib.request.Request(base+path,data=opts.get('body','').encode() if 'body' in opts else None,method=opts.get('method','GET'),headers={'Content-Type':'application/json'});res=urllib.request.urlopen(q,timeout=10);return {'status':res.status,'text':res.read().decode()}
  except urllib.error.HTTPError as e:return {'status':e.code,'text':e.read().decode()}
 page.expose_function('httpBridge',bridge)
 page.set_content((root/'code/index.html').read_text().replace('<script>','<script>window.fetch=async (p,o={})=>{let r=await window.httpBridge(p,o);return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.text)}};</script><script>',1));page.wait_for_selector('#catalog table');page.wait_for_selector('#kpis table');page.wait_for_selector('#batch tr');assert page.locator('#catalog table tr').count()==11;assert page.locator('#batch tr').count()==5;logs.append('Catalogue 10 rows, demo 5 municipalities, KPI panel: PASS')
 page.locator('#city').select_option('Gostivar');page.locator('#name').fill('Tax payment');page.locator('#description').fill('Pay municipal property tax online using a debit card.');page.get_by_role('button',name='Classify service').click();page.wait_for_selector('#result strong');assert page.locator('#result strong').all_text_contents()==['Tax','Online'];page.screenshot(path=str(root/'evidence/01_Classification.png'));logs.append('Valid English classification: PASS')
 page.get_by_role('button',name='Clear description').click();page.get_by_role('button',name='Classify service').click();page.wait_for_selector('#result .error');assert 'required' in page.locator('#result .error').inner_text();page.screenshot(path=str(root/'evidence/02_Invalid_Input.png'));logs.append('Blank description validation: PASS')
 page.locator('#city').select_option('Centar');page.locator('#name').fill('Synthetic case 14');page.locator('#description').fill('Lexoni informacionin për afatet e tatimit të pronës');page.get_by_role('button',name='Classify service').click();page.wait_for_selector('#result strong');assert page.locator('#result strong').all_text_contents()==['Tax','Information'];page.screenshot(path=str(root/'evidence/03_Albanian.png'));logs.append('Albanian regression example: PASS')
 page.locator('#catalog').screenshot(path=str(root/'evidence/04_Public_Catalogue.png'));page.locator('#kpis').screenshot(path=str(root/'evidence/05_KPI_Table.png'));assert not errors,errors;logs.append('No uncaught browser JavaScript exceptions during checks: PASS');b.close()
srv.shutdown();srv.server_close();(root/'evidence/Browser_Test_Log.txt').write_text('Actual browser UI via fetch bridge to a running local HTTP server; not a recording from student Mac.\n'+'\n'.join(logs)+'\n');print('\n'.join(logs))

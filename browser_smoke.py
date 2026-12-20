from playwright.sync_api import sync_playwright
from pathlib import Path
import time, json
import os
base=os.environ.get('BASE_URL','http://127.0.0.1:8000/')
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for name in ['GateCraft']:
  c=b.new_context(viewport={'width':1280,'height':800});page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  page.goto(base);print(name, 'loaded',flush=True)
  if True:
   page.locator('#half').click();assert page.locator('[data-node]').count()==6;page.locator('#step').click();assert 'Tick 1' in page.locator('#status').inner_text();page.locator('#latch').click();page.locator('#play').click();page.wait_for_timeout(500);page.locator('#pause').click();assert page.locator('[data-wire]').count()==6
   page.locator('[data-node="Q"] rect').click();page.locator('#delete').click();assert page.locator('[data-node]').count()==5;assert page.locator('[data-wire]').count()==2
   page.locator('#half').click();page.locator('[data-node="A"] rect').click();page.locator('#toggle').click();assert ' = 1' in page.locator('#status').inner_text()
   page.locator('#step').click();page.locator('#step').click();assert page.locator('[data-node="SUM"]').text_content().endswith('1')
   with page.expect_download() as d:
    page.locator('#export').click()
   circuit=json.loads(Path(d.value.path()).read_text());assert len(circuit['nodes'])==6 and len(circuit['wires'])==6
   page.locator('#clear').click();assert page.locator('[data-node]').count()==0;page.locator('#undo').click();assert page.locator('[data-node]').count()==6
   page.locator('#import').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{invalid'});page.wait_for_function("document.querySelector('#status').textContent.startsWith('Import rejected')");assert page.locator('[data-node]').count()==6
   page.locator('#clear').click();page.locator('#import').set_input_files({'name':'good.json','mimeType':'application/json','buffer':json.dumps(circuit).encode()});page.wait_for_function("document.querySelectorAll('[data-node]').length===6");assert page.locator('[data-wire]').count()==6
  assert not errors,errors
  page.wait_for_timeout(200);page.screenshot(path='screenshot.jpg',type='jpeg',quality=88,full_page=True)
  page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(200);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),name+' horizontal overflow'
  assert not errors,errors
  print(name,'browser smoke PASS',flush=True);c.close()
 b.close()

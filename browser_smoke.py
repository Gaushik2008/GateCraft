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
   page.locator('#half').click();assert page.locator('[data-node]').count()==6;
   paths=page.locator('[data-wire]').evaluate_all('(els)=>els.map(e=>e.getAttribute("d"))')
   assert paths[0].split(' H')[1].split(' V')[0]!=paths[1].split(' H')[1].split(' V')[0], 'Independent sources overlap'
   page.locator('#step').click();assert 'Tick 1' in page.locator('#status').inner_text();page.locator('#latch').click();page.locator('#play').click();page.wait_for_timeout(500);page.locator('#pause').click();assert page.locator('[data-wire]').count()==6
   page.locator('[data-node="Q"] rect').click();page.locator('#delete').click();assert page.locator('[data-node]').count()==5;assert page.locator('[data-wire]').count()==2
   page.locator('#half').click();page.locator('[data-node="A"] rect').click();page.locator('#toggle').click();assert ' = 1' in page.locator('#status').inner_text()
   page.locator('#step').click();page.locator('#step').click();assert page.locator('[data-node="SUM"]').text_content().endswith('1')
   with page.expect_download() as d:
    page.locator('#export').click()
   circuit=json.loads(Path(d.value.path()).read_text());assert len(circuit['nodes'])==6 and len(circuit['wires'])==6
   page.locator('#clear').click();assert page.locator('[data-node]').count()==0;page.locator('#undo').click();assert page.locator('[data-node]').count()==6
   page.locator('#import').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{invalid'});page.wait_for_function("document.querySelector('#status').textContent.startsWith('Import rejected')");assert page.locator('[data-node]').count()==6
   page.locator('#clear').click();page.locator('#import').set_input_files({'name':'good.json','mimeType':'application/json','buffer':json.dumps(circuit).encode()});page.wait_for_function("document.querySelectorAll('[data-node]').length===6");assert page.locator('[data-wire]').count()==6
   # Build, wire and simulate a new circuit as a judge would.
   page.locator('#clear').click()
   def board_click(x,y):
    pt=page.locator('#board').evaluate("(e,p)=>{const q=e.createSVGPoint();q.x=p[0];q.y=p[1];const r=q.matrixTransform(e.getScreenCTM());return [r.x,r.y]}",[x,y])
    page.mouse.click(*pt)
   for t,x,y in [('INPUT',100,180),('NOT',380,180),('LED',700,180)]:
    page.locator('[data-tool="'+t+'"]').click();board_click(x,y)
   assert page.locator('[data-node]').count()==3
   page.keyboard.press('Escape');assert page.locator('[data-tool="LED"]').get_attribute('aria-pressed')=='false';board_click(300,350);assert page.locator('[data-node]').count()==3
   src=page.locator('[data-node]').nth(0).locator('[data-out]');dst=page.locator('[data-node]').nth(1).locator('[data-in="0"]')
   src.click();assert page.locator('#wire-preview').count()==1;dst.click();assert page.locator('[data-wire]').count()==1
   src=page.locator('[data-node]').nth(1).locator('[data-out]');dst=page.locator('[data-node]').nth(2).locator('[data-in="0"]')
   a=src.bounding_box();b2=dst.bounding_box();page.mouse.move(a['x']+a['width']/2,a['y']+a['height']/2);page.mouse.down();page.mouse.move(b2['x']+b2['width']/2,b2['y']+b2['height']/2,steps=12);page.mouse.up()
   assert page.locator('[data-wire]').count()==2;assert page.locator('#wire-preview').count()==0
   page.locator('#step').click();page.locator('#step').click();assert page.locator('[data-node]').nth(2).text_content().endswith('1')
   page.locator('#undo').click();assert page.locator('[data-wire]').count()==1;page.locator('#redo').click();assert page.locator('[data-wire]').count()==2
   page.locator('#half').click()
   page.locator('#wire-from').select_option('B');page.locator('#wire-to').select_option(json.dumps(['X',0],separators=(',',':')))
   page.locator('#wire-connect').click();assert 'replaced previous wire' in page.locator('#status').inner_text()
   assert page.evaluate("g.wires.find(w=>w.to==='X'&&w.pin===0).from")=='B'
   page.locator('#undo').click();assert page.evaluate("g.wires.find(w=>w.to==='X'&&w.pin===0).from")=='A'
   page.locator('#redo').click();assert page.evaluate("g.wires.find(w=>w.to==='X'&&w.pin===0).from")=='B'
   page.locator('#half').click()
  assert not errors,errors
  page.wait_for_timeout(200);page.screenshot(path='screenshot.jpg',type='jpeg',quality=88,full_page=True)
  page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(200);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),name+' horizontal overflow'
  # Validate rendered controls at the phone breakpoint; intentionally tiny pixel
  # cells and color swatches are excluded from the general target-size contract.
  assert page.evaluate('''() => [...document.querySelectorAll('button:not(#grid button):not(#palette button), select')].filter(e=>e.getClientRects().length && getComputedStyle(e).visibility!=='hidden').every(e=>{const r=e.getBoundingClientRect();return r.width>0 && r.height>=38 && r.left>=-1 && r.right<=innerWidth+1})'''), 'Mobile controls clipped or too small'
  page.screenshot(path='screenshot-mobile.jpg',type='jpeg',quality=88,full_page=True)
  page.locator('#fit-board').click();assert page.locator('#workspace').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
  for width,height in [(320,700),(768,1024),(1024,768),(1440,900)]:
   page.set_viewport_size({'width':width,'height':height});page.wait_for_timeout(80);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  page.locator('#fit-board').click()
  assert not errors,errors
  print(name,'browser smoke PASS',flush=True);c.close()
 b.close()

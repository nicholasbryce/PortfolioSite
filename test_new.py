from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import threading
import re, base64
from functools import partial
root=Path(__file__).resolve().parent
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('https://fonts.googleapis.com/**',lambda r:r.abort());page.route('https://fonts.gstatic.com/**',lambda r:r.abort());page.set_default_timeout(5000);page.route("https://fonts.googleapis.com/**",lambda r:r.abort());page.route("https://fonts.gstatic.com/**",lambda r:r.abort())
 def load(f):
  global page
  viewport=page.viewport_size;page.close();page=b.new_page(viewport=viewport,accept_downloads=True);page.on('pageerror',lambda e:errors.append(str(e)));page.set_default_timeout(5000);page.route("https://fonts.googleapis.com/**",lambda r:r.abort());page.route("https://fonts.gstatic.com/**",lambda r:r.abort())
  h=(root/f).read_text();h=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+ (root/m[1]).read_text()+'</script>',h);h=re.sub(r'<link rel="stylesheet" href="([^"]+)">',lambda m:'<style>'+ (root/m[1]).read_text()+'</style>',h);h=re.sub(r'@import[^\n]*;', '', h);h=re.sub(r'src="(preview-[^"]+\.svg)"',lambda m:'src="data:image/svg+xml;base64,'+base64.b64encode((root/m[1]).read_bytes()).decode()+'"',h);page.set_content(h,wait_until='domcontentloaded')
 def click(s):page.locator(s).click()
 def open_demo():
  assert page.locator('.case-demo').get_attribute('open') is None
  click('.case-demo > summary')
  assert page.locator('.case-demo').get_attribute('open') is not None
 def text(s):return page.locator(s).inner_text()
 def select(s,v):page.locator(s).select_option(str(v))
 tabs = ['index.html', 'case-studies.html', 'contact.html']
 for target in tabs:
  load(target)
  assert page.locator('.portfolio-nav nav a').evaluate_all("(links) => links.map(link => link.getAttribute('href'))") == tabs
  assert page.locator('.portfolio-nav [aria-current="page"]').get_attribute('href') == target
 load('case-studies.html')
 assert page.locator('.featured-project').count()==3
 assert page.locator('.project-analysis').count()==3
 assert page.locator('.featured-project[open]').count()==0
 summaries = page.locator('.featured-project-header')
 summaries.first.press('Enter')
 assert page.locator('#knowledge-base[open]').count()==1
 page.locator('#knowledge-base .project-analysis summary').click()
 assert page.locator('.project-analysis[open]').count()==1
 summaries.nth(1).click()
 assert page.locator('#reconciliation[open]').count()==1
 assert page.locator('.featured-project[open]').count()==1
 assert page.locator('#reconciliation .walkthrough-steps li').count()==4
 summaries.nth(1).press('Space')
 assert page.locator('.featured-project[open]').count()==0
 links = page.locator('.featured-link').evaluate_all("(links) => links.map(link => link.getAttribute('href'))")
 assert links == ['case-intelligence.html#evidence','case-data.html#api-reconciliation','case-agent.html#api-contract']
 for link in set(links):
  destination, anchor = link.split('#')
  load(destination)
  assert page.locator('#'+anchor).count()==1
 for f in ['data','process','intelligence','requirements','finance','agent','retrieval']:
  load(f'case-{f}.html')
  assert page.locator('#evidence').count()==1
  assert page.locator('main a[href="case-studies.html"]').count()>=1
  assert page.locator('.case-demo').get_attribute('open') is None
  assert page.locator('#theme, #themeToggle').count()==0
  assert page.locator('html').get_attribute('data-theme')=='terminal'
  print('PASS case page, index link, collapsed demo, terminal appearance:',f)
 load('case-agent.html');open_demo();assert page.locator('#execute').is_disabled();click('#advance');click('#advance');assert page.locator('#execute').is_disabled();click('#approve');click('#execute');assert 'committed once' in text('#agent-status');click('#retry');assert 'Duplicate' in text('#agent-status');click('#restart');click('#advance');click('#advance');click('#approve');click('#execute');assert 'Duplicate' in text('#agent-status');assert page.locator('#experiment tbody tr').count()==1
 for i in [2,3,4]:
  select('#scenario',i);click('#advance');click('#advance');assert page.locator('#approve').is_disabled() and page.locator('#execute').is_disabled();assert 'Policy blocked' in text('#agent-status')
 select('#scenario',5);click('#advance');click('#advance');click('#approve');click('#execute');assert 'no write' in text('#agent-status');click('#recover');click('#execute');assert page.locator('#experiment tbody tr').count()==2
 select('#scenario',1);click('#advance');click('#advance');click('#reject');assert page.locator('#execute').is_disabled();click('#restart');click('#advance');click('#advance');click('#approve');click('#execute');assert page.locator('#experiment tbody tr').count()==3
 page.locator('#volume').fill('200');click('#calculate');assert '42.5' in text('#experiment');page.locator('#adoption').fill('101');click('#calculate');assert 'valid numbers' in text('#value-error')
 with page.expect_download() as d:click('#download')
 assert d.value.suggested_filename=='agent-audit.json';print('PASS agent approval, reject, policy, recovery, idempotency, value inputs, export')
 load('case-retrieval.html');open_demo();click('#run');assert 'BLOCKED' in text('#release');select('#question',1);assert 'Restricted evidence exposed' in text('#experiment');select('#mode','governed');assert page.locator('#download').is_disabled();click('#run');assert 'PASS' in text('#release'),text('#experiment');assert '8 / 8' in text('#experiment');assert '3 / 3' in text('#experiment');select('#depth',4);click('#run');assert 'PASS' in text('#release');select('#question',5);assert 'Insufficient authorized evidence' in text('#experiment')
 with page.expect_download() as d:click('#download')
 assert d.value.suggested_filename=='retrieval-evaluation.json';print('PASS retrieval baseline failure, governed pass, depth, abstention, export')
 # Check mobile widths.
 page.set_viewport_size({'width':390,'height':844})
 for f in ['index','case-studies','lab','contact','case-data','case-process','case-intelligence','case-requirements','case-finance','case-agent','case-retrieval']:
  load(f+'.html');w=page.evaluate('({scroll:document.documentElement.scrollWidth,inner:innerWidth})');print('mobile',f,w);assert w['scroll']==w['inner'];assert page.locator('.portfolio-nav nav').is_visible()
 assert not errors,errors
 b.close()
server.shutdown()

from pathlib import Path
import re
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':1440,'height':1100}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 h=(root/'lab.html').read_text();h=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+ (root/m[1]).read_text()+'</script>',h);h=re.sub(r'<link rel="stylesheet" href="([^"]+)">',lambda m:'<style>'+ (root/m[1]).read_text()+'</style>',h);h=re.sub(r'@import[^\n]*;','',h);page.set_content(h,wait_until='domcontentloaded')
 click=lambda s:page.locator(s).first.click(); text=lambda s:page.locator(s).inner_text()
 assert page.locator('#atlas-demo').get_attribute('open') is None
 click('#atlas-demo > summary')
 assert page.locator('html').get_attribute('data-theme')=='terminal'
 assert '0 held' in text('.world-index');page.locator('#world').screenshot(path='/mnt/data/atlas-v12.png')
 click('[data-world=architecture]');page.locator('#world-layer').fill('2');page.locator('#world-layer').dispatch_event('change');assert '2/5' in text('.world-map');page.locator('#world').screenshot(path='/mnt/data/atlas-architecture-v12.png');click('[data-world=map]')
 click('[data-world=inject]');assert '1 held' in text('.world-index');page.locator('#world-record').select_option('2');click('[data-trace="3"]');assert 'Ambiguous identity' in text('.world-evidence');click('[data-world=repair]');assert '0 held' in text('.world-index');page.locator('#world-scenario').select_option('project');click('[data-world=inject]');assert '1 held' in text('.world-index');click('[data-world=repair]');page.locator('#world-scenario').select_option('rule');click('[data-world=inject]');assert '4/5' in text('.world-lower');click('[data-world=repair]');assert '5/5' in text('.world-lower');click('.world-index [data-district="4"]');assert 'Financial decision support' in text('#workspace');click('#reset');assert '0 held' in text('.world-index');page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),page.evaluate('document.documentElement.scrollWidth');assert not errors,errors;print('PASS Atlas map, layers, real record trace, fault scenarios, navigation, reset, terminal default, mobile width');b.close()

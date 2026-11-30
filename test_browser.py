"""Chromium DOM integration tests; inline actual packaged assets to avoid local-navigation sandbox restrictions."""
from pathlib import Path
import re, os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(3500)
    def load(name):
        global page
        page.close(); page=browser.new_page(viewport={"width":1440,"height":1000},accept_downloads=True); page.on("pageerror",lambda e:errors.append(str(e))); page.set_default_timeout(5000)
        h=(root/name).read_text()
        h=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+ (root/m[1]).read_text()+'</script>',h)
        h=re.sub(r'<link rel="stylesheet" href="([^"]+)">',lambda m:'<style>'+ (root/m[1]).read_text()+'</style>',h)
        h=re.sub(r"@import[^\n]*;", "", h)
        page.set_content(h,wait_until="domcontentloaded",timeout=12000)
        if name == 'lab.html':
            page.locator('#atlas-demo > summary').click()
        if name.startswith('case-'):
            page.locator('.case-demo > summary').click()
    def click(sel): page.locator(sel).first.click()
    def txt(sel): return page.locator(sel).inner_text()
    def contains(sel,value): assert value in txt(sel),(sel,value,txt(sel)[:300])
    load('case-data.html')
    for inject,resolve in [('[data-atlas=fault]','[data-work=fix]'),('[data-work=ambig]','[data-atlas=repair]'),('[data-work=ambig]','[data-work=fix]')]:
        click(inject);contains('.identity-evidence','E01 and E04');contains('#metrics','119');contains('#feedback','held for review');click(resolve);contains('.identity-evidence','Unique match confirmed: E01');contains('#metrics','120');contains('#feedback','conflicting alias removed');assert page.locator('#wb-filter').input_value()=='all'
    click('[data-work=ambig]');click('[data-work=ambig]');contains('.identity-evidence','E01 and E04');click('[data-work=fix]')
    page.locator('#wb-alias').fill('unknown@company.test');page.locator('#wb-hours').fill('48');click('[data-work=add]');contains('#metrics','121');page.locator('#wb-filter').select_option('Held');contains('#atlas','unknown@company.test');click('[data-work=ambig]');click('[data-atlas=repair]');page.locator('#wb-filter').select_option('Held');contains('#atlas','unknown@company.test');click('[data-work=dup]');contains('#atlas','Duplicate record ID');click('#reset');contains('#metrics','120');click('[data-phase="0"]');click('[data-atlas=grow]');contains('#atlas','Design stage 2 of 6');click('[data-atlas=explode]');click('[data-node=usage]');click('[data-record="0"]');click('[data-work=next]');click('[data-work=prev]');click('[data-work=pagenext]');click('[data-work=pageprev]');click('[data-work=replay]');print('PASS real DOM data architecture / cross-panel controls')
    load('case-process.html');click('[data-view=current]');click('[data-view=future]');click('[data-view=fault]');[click('[data-view=next]') for _ in range(3)];assert page.locator('[data-view=next]').is_disabled();contains('#atlas','held');click('[data-view=repair]');[click('[data-view=next]') for _ in range(5)];click('[data-view=tests]');click('[data-action=post]');contains('#status','Ledger posted');click('[data-view=restart]');print('PASS real DOM process gates')
    load('case-intelligence.html');click('[data-work=aifault]');[click('[data-work=ainext]') for _ in range(3)];contains('#atlas','Conflicting discipline evidence');click('[data-work=reject]');contains('#atlas','Returned; release blocked');page.locator('#wb-correction').select_option('Electrical');click('[data-work=approve]');contains('#atlas','Published: Electrical');page.locator('#wb-asset').select_option('1');page.locator('#wb-asset').select_option('0');contains('#atlas','Published: Electrical');click('#atlas details summary');click('[data-view=question1]');assert page.locator('#atlas details').get_attribute('open') is not None;click('[data-view=fault]');click('[data-view=repair]');click('[data-work=aireplay]');print('PASS real DOM AI review / evidence controls')
    load('case-requirements.html');click('[data-view=fault]');click('[data-view=tests]');contains('#atlas','4 / 5 passed');click('[data-view=repair]');click('[data-view=tests]');contains('#atlas','5 / 5 passed');click('[data-action=rule]');click('[data-action=tests]');contains('#workspace','4/5 tests passed');click('[data-view=restart]');click('[data-view=grow]');print('PASS real DOM requirements')
    load('case-finance.html');baseline=txt('#metrics');click('[data-view=fault]');assert txt('#metrics')!=baseline;click('[data-view=repair]');assert txt('#metrics')==baseline;page.locator('#demand').fill('90');page.locator('#seats').fill('30');page.locator('#restricted').check();click('[data-action=commercial]');contains('#atlas','NOT ELIGIBLE');assert page.locator('#demand').input_value()=='90';assert page.locator('#seats').input_value()=='30';contains('#workspace','$108,000');click('[data-view=restriction]');contains('#workspace','$72,000');print('PASS real DOM finance inputs')
    load('lab.html');click('[data-work=ambig]');click('[data-tab="4"]');contains('#metrics','$1,920');click('[data-tab="0"]');click('[data-atlas=repair]');click('[data-tab="4"]');assert '$1,920' not in txt('#metrics');click('#theme')
    with page.expect_download() as dl: click('#export')
    assert dl.value.suggested_filename=='fictional-audit.json';print('PASS real DOM shared state / audit export / theme')
    assert not errors,errors
    browser.close()

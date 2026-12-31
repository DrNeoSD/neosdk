#!/usr/bin/env python3
"""Play the game in a headless phone-sized browser. Run from the repo root."""
import threading,http.server,functools,os
from playwright.sync_api import sync_playwright
root=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=root))
threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':375,'height':667},has_touch=True); pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://127.0.0.1:8765/'); pg.wait_for_timeout(1500)
    pg.locator('#list button').first.click()
    P,S=pg.evaluate('LEVELS.easy[0]'); cells=pg.locator('#grid .c'); pad=pg.locator('#pad button')
    e=[i for i in range(81) if P[i]=='0']
    cells.nth(e[0]).click(); pg.click('#notes'); pad.nth(0).click(); pad.nth(4).click()
    assert cells.nth(e[0]).inner_text().split()==['1','5']
    pg.click('#notes'); pg.click('#undo'); assert cells.nth(e[0]).inner_text().split()==['1']
    r=e[0]//9; given=next(P[i] for i in range(r*9,r*9+9) if P[i]!='0')
    pad.nth(int(given)-1).click(); assert 'bad' in cells.nth(e[0]).get_attribute('class')
    pg.click('#hint'); assert 'wrong' in pg.inner_text('#msg')
    pg.click('#erase'); pg.click('#hint'); assert cells.nth(e[0]).inner_text()==S[e[0]]
    pg.screenshot(path='/tmp/play.png')
    pg.reload(); pg.locator('#list button').first.click(); assert cells.nth(e[0]).inner_text()==S[e[0]]
    for i in e[1:]: cells.nth(i).click(); pad.nth(int(S[i])-1).click()
    assert 'Solved' in pg.inner_text('#msg'); pg.click('#back'); assert '1 / 100' in pg.inner_text('#stats')
    pg.screenshot(path='/tmp/home.png')
    ctx.set_offline(True); pg.reload(); assert pg.locator('#list button').count()==100
    assert not errs,errs
    print('ALL TESTS PASSED'); b.close()
srv.shutdown()

import asyncio, pathlib
from playwright.async_api import async_playwright
D=pathlib.Path.cwd()
(D/'test.html').write_text('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'+(D/'fete-prototype.html').read_text()+'</body></html>')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for W in (1280,390):
      pg=await b.new_page(viewport={'width':W,'height':1000}); await pg.add_init_script("window.__openAll=1"); await pg.add_init_script("try{localStorage.setItem('bunting.tour','{\"seen\":true}')}catch(e){}"); pg.set_default_timeout(5000); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
      await pg.goto('file://'+str(D/'test.html')); await pg.wait_for_timeout(200)
      async def st(n,c):
        try: await c; print(W,'ok',n)
        except Exception as e: print(W,'FAIL',n,str(e)[:200])
      await st('demo', pg.click('[data-demo="tony"]'))
      # Mum's 60th (e2) has no venue booked yet
      await pg.evaluate("__dbg.S.event=__dbg.S.events.find(e=>e.id==='e2');__dbg.S.lines=__dbg.S.event.lines;__dbg.S.search.cat='venue';__dbg.S.search.date=null;__dbg.S.search.guests=null;__dbg.setView('search')")
      await st('open downland', pg.click('.sup:has-text("Downland Barn")'))
      print(W,'accom note', (await pg.locator('.modal h3:has-text("Accommodation") ~ p').inner_text())[:200] if await pg.locator('.modal h3:has-text("Accommodation")').count() else 'MISSING')
      await st('confirm', pg.click('.modal [data-confirm]')); await st('book', pg.click('.modal [data-book]')); await pg.wait_for_timeout(200)
      sup=await pg.evaluate("(()=>{const e=__dbg.S.events.find(x=>x.id==='e2');const l=e.lines.find(x=>x.cat==='venue');return l&&l.booking?l.booking.sup:null})()")
      print(W,'booked sup', sup)
      await st('open booking', pg.click('[data-booking="venue"]'))
      print(W,'accom card', await pg.locator('.modal h3:has-text("Accommodation")').count())
      before=(await pg.locator('.modal .kv b').first.inner_text())
      await pg.fill('#ac-rooms','2'); await pg.dispatch_event('#ac-rooms','change'); await pg.wait_for_timeout(150)
      await pg.fill('#ac-nights','2'); await pg.dispatch_event('#ac-nights','change'); await pg.wait_for_timeout(150)
      print(W,'added to balance', (await pg.locator('.modal .fields b.num').inner_text()) if await pg.locator('.modal .fields b.num').count() else 'MISSING')
      after=(await pg.locator('.modal .kv b').first.inner_text())
      print(W,'total before/after', before, after)
      accom=await pg.evaluate("(()=>{const e=__dbg.S.events.find(x=>x.id==='e2');const l=e.lines.find(x=>x.cat==='venue');return l.booking.accom})()")
      print(W,'booking.accom', accom)
      await st('close', pg.click('.modal [data-close]'))
      # supplier side: Downland Barn's pricing tab should show the accommodation card
      await pg.evaluate("""(()=>{const sid='downland';const d=__dbg.SUPDATA[sid]||(__dbg.SUPDATA[sid]={others:[],ownClients:[],requests:[],sthreads:{},support:[]});Object.assign(__dbg.S,{viewAs:sid,supplierAs:sid,others:d.others,ownClients:d.ownClients,requests:d.requests,sthreads:d.sthreads,support:d.support,sActive:'bunting',supTab:'pricing',pkgEdit:0,modal:null});__dbg.setView('supplier')})()""")
      print(W,'supplier accom toggle', await pg.locator('[data-accomon]').count(), 'checked', await pg.locator('[data-accomon]').is_checked() if await pg.locator('[data-accomon]').count() else None)
      print(W,'supplier accom fields', await pg.locator('[data-accom]').count())
      await st('untick accom (js)', pg.evaluate("document.querySelector('[data-accomon]').click()")); await pg.wait_for_timeout(150)
      print(W,'accom on after untick', await pg.evaluate("__dbg.SUP.downland.accom.on"), 'fields after off', await pg.locator('[data-accom]').count())
      await st('retick accom (js)', pg.evaluate("document.querySelector('[data-accomon]').click()")); await pg.wait_for_timeout(150)
      print(W,'accom on after retick', await pg.evaluate("__dbg.SUP.downland.accom.on"), 'fields after on', await pg.locator('[data-accom]').count())
      print(W,'errs',errs)
    await b.close()
asyncio.run(main())

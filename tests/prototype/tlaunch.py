# Supplier-ready checks: 5% commission everywhere, direct supplier link, no pretend login, demo dates that don't expire, phone layout.
import asyncio, pathlib, re
from playwright.async_api import async_playwright
D=pathlib.Path.cwd()
(D/'test.html').write_text('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'+(D/'fete-prototype.html').read_text()+'</body></html>')
URL='file://'+str(D/'test.html')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for W in (1280,390):
      pg=await b.new_page(viewport={'width':W,'height':844}); pg.set_default_timeout(5000); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
      def check(ok,n,extra=''): print(W,'ok' if ok else 'FAIL',n,extra)
      await pg.goto(URL); await pg.wait_for_timeout(200)
      check(await pg.locator('input[type=password], button:has-text("Google"), button:has-text("Apple")').count()==0,'no pretend login')
      check(await pg.locator('#tourroot .tourcard').count()==0,'tour does not cover the headline')
      check(await pg.evaluate("getComputedStyle(document.body).margin")=='0px','no gap round the page')
      await pg.goto('about:blank'); await pg.goto(URL+'#suppliers'); await pg.wait_for_timeout(200)
      check(await pg.locator('[data-demo="supplier"]').count()==1,'supplier link opens the supplier side')
      check(await pg.locator('.login [data-tourstart="supplier"]').count()==1,'supplier tour offered')
      check('payments' not in (await pg.locator('.lside').inner_text()).lower(),'no free payments promise on sign-in')
      await pg.click('[data-lmode="signup"]'); await pg.fill('#lg-name','Test Kitchen'); await pg.click('#loginform button[type=submit]')
      t=await pg.locator('.obside').inner_text(); check('Only pay 5%' in t and 'payment links' not in t,'sign-up shows 5%',t.replace('\n',' ')[:140])
      await pg.evaluate("__dbg.loadAccount('supplier');__dbg.S.supTab='pricing';__dbg.setView('supplier')")
      t=await pg.locator('#app').inner_text(); check('Bunting fee (5%)' in t and '8%' not in t,'pricing preview uses 5%',str(re.findall(r'Bunting fee \([^)]*\)[^\n]*',t)))
      await pg.evaluate("__dbg.loadAccount('tony');__dbg.setView('workspace')")
      check(await pg.locator('[data-report]').count()==2,'report a problem available')
      age=await pg.evaluate("(Date.now()-Date.parse(__dbg.S.pastEvent.date))/864e5"); check(13<=age<22,'past party is recent',str(round(age)))
      check(await pg.evaluate("new Date(__dbg.S.pastEvent.date).getUTCDay()")==6,'past party is a Saturday')
      if W==390:
        h=await pg.evaluate("document.querySelector('.nav').offsetHeight"); check(h<=112,'phone header is two rows',str(h))
        check(await pg.evaluate("document.documentElement.scrollWidth")<=390,'no sideways scroll')
      print(W,'errs',errs); await pg.close()
    await b.close()
asyncio.run(main())

"""Public fetch success/failure/cancel and evidence layout; local fixture APIs."""
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:15173'
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 mode=['success'];pending=[]
 def mock(route):
  if route.request.url.endswith('/college/notices/fetch-url'):
   if mode[0]=='cancel':pending.append(route);return
   if mode[0]=='error':route.fulfill(status=400,json={'success':False,'message':'网站拒绝自动访问（HTTP 403）'});return
   route.fulfill(json={'success':True,'data':{'url':'https://www.example.edu.cn/','title':'校园门户','publishedAt':'需核实','body':'通知正文：欢迎查看本校公开招生通知。'*20}});return
  route.abort()
 page.route(BASE+'/api/**',mock);page.goto(BASE+'/preview?module=opps')
 url=page.get_by_role('textbox',name='官网通知链接',exact=True);url.fill('https://www.example.edu.cn/')
 page.get_by_role('button',name='抓取正文',exact=True).click();page.get_by_text('已提取',exact=False).first.wait_for()
 assert '已成功抓取并填入' in page.locator('.fetch-status').inner_text()
 assert page.get_by_role('textbox',name='通知原文',exact=True).input_value()=='通知正文：欢迎查看本校公开招生通知。'*20
 mode[0]='error';page.get_by_role('button',name='抓取正文',exact=True).click();page.locator('.fetch-status.failed').wait_for();assert '403' in page.locator('.fetch-status').inner_text()
 mode[0]='cancel';page.get_by_role('button',name='抓取正文',exact=True).click();page.get_by_role('button',name='取消',exact=True).click();page.get_by_text('已取消抓取',exact=False).wait_for();assert page.get_by_role('button',name='抓取正文',exact=True).is_enabled()
 page.get_by_role('button',name='载入竞赛招募样例',exact=True).click()
 page.locator('.verdict').wait_for();assert page.locator('.verdict').inner_text() in ['符合申报条件','需进一步核实','条件暂不满足 / 已截止']
 quote=page.locator('.quote-block').first;assert quote.count() and quote.get_attribute('open') is None;quote.locator('summary').click();assert quote.locator('blockquote').is_visible()
 assert page.locator('.opportunity-kv').is_visible()
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1000});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 assert not errors,errors
 print('PASS: extracted-count/homepage guidance, explicit error, cancellation resets busy, Chinese verdict, folded full quotes, KV layout, desktop/mobile (fixture APIs)')
 b.close()

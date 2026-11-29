"""Edge UI regression with fixture APIs/SSE. Vite :15173; no paid AI or public backend calls."""
import json,re
from urllib.parse import urlparse
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:15173'
USER={'userId':77,'userCode':'ui_fixture','displayName':'界面测试','systemRole':'USER','mustChangePassword':False,'passwordEnabled':False}
LINKS=[{'title':'高校公开报名通知标题'+str(i),'url':'https://college.example/info/'+str(i)+'.htm'} for i in range(3)]
BODY='发布时间：2026年11月29日。申请面向大三本科生。请提交申请表和成绩单。请于12月10日前报送学院办公室。'
HTML="""<html><body><h1>交互式试验画布</h1><button onclick="parent.postMessage({type:'argus-sim-records',rows:[{x:1,B:2}]},'*')">记录数据点</button><svg viewBox='0 0 900 500'><circle cx='400' cy='200' r='90' fill='teal'/></svg></body></html>"""
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];calls=[];fetch_mode=['list']
 page.on('pageerror',lambda e:errors.append(str(e)))
 def mock(route):
  path=urlparse(route.request.url).path.removeprefix('/api');body=route.request.post_data_json if route.request.post_data else None
  if path=='/auth/refresh':data={'accessToken':'ui-fixture','currentUser':USER}
  elif path=='/auth/me':data=USER
  elif path=='/groups/my':data={'ownedGroups':[],'joinedGroups':[],'pendingInvitations':[]}
  elif path=='/college/workspace':data={'revision':1,'payload':'{}'} if route.request.method=='GET' else 2
  elif path=='/college/practice/simulate-stream':
   calls.append(body);result={'title':'霍尔效应动态模拟','summary':'这是测试接口返回的仿真，不是真实模型验收。','html':HTML,'usedModel':'fixture-model','reasoningMode':'fast'}
   route.fulfill(content_type='text/event-stream',body='event: done\ndata: '+json.dumps(result,ensure_ascii=False)+'\n\n');return
  elif path=='/college/notices/fetch-url':
   if fetch_mode[0]=='fail':route.fulfill(status=400,json={'success':False,'message':'HTTP 403'});return
   data={'url':body['url'],'title':'高校通知','publishedAt':'2026年11月29日','body':BODY,'links':LINKS if '/list' in body['url'] else []}
  else:route.abort();return
  route.fulfill(json={'success':True,'data':data})
 page.route(BASE+'/api/**',mock)
 page.goto(BASE+'/app/college');page.locator('.task-card').first.wait_for();assert '核心优势' not in page.locator('body').inner_text()
 page.goto(BASE+'/app/college/practice');page.locator('.prompt-gallery button').first.wait_for()
 assert page.locator('.prompt-gallery button').count()==6 and page.get_by_role('combobox').count()==0
 assert '7 套' not in page.locator('body').inner_text()
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(350);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 page.set_viewport_size({'width':1440,'height':1000});page.wait_for_timeout(350)
 page.screenshot(path=str(Path(__file__).resolve().parents[1]/'docs/ai-lab-setup-1440.png'),full_page=True)
 page.locator('.prompt-gallery button').first.click();assert '霍尔' in page.get_by_label('实验名称（选填）',exact=True).input_value()
 page.get_by_role('button',name='生成模拟实验 →',exact=True).click();page.wait_for_url('**/practice/lab');page.locator('iframe').wait_for()
 assert calls[-1]['reasoningMode']=='fast'
 assert not page.locator('.sidebar').is_visible();assert not page.locator('.topbar').is_visible()
 frame=page.locator('iframe');page.wait_for_timeout(350);assert frame.bounding_box()['width']>=page.evaluate('document.documentElement.clientWidth')-50;assert frame.bounding_box()['height']>=680
 assert frame.get_attribute('sandbox')=='allow-scripts'
 page.frame_locator('iframe').get_by_role('button',name='记录数据点').click();page.get_by_role('button',name='保存快照',exact=True).click()
 page.get_by_role('button',name='实验笔记',exact=True).click();page.get_by_role('textbox',name=re.compile('实验猜想')).fill('电流增大时磁场如何变化？')
 page.get_by_role('button',name='Close this dialog').click()
 page.get_by_role('button',name='AI 助教',exact=True).click();page.get_by_role('heading',name='AI 实验助教',exact=True).wait_for();page.get_by_role('button',name='Close this dialog').click()
 with page.expect_download() as download:page.get_by_role('button',name='导出记录 · 1',exact=True).click()
 assert download.value.suggested_filename.endswith('.csv')
 page.screenshot(path=str(Path(__file__).resolve().parents[1]/'docs/immersive-lab-1440.png'),full_page=True)
 page.set_viewport_size({'width':390,'height':900});page.wait_for_timeout(350);assert frame.bounding_box()['width']>=350;assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');page.set_viewport_size({'width':1440,'height':1000});page.wait_for_timeout(350)
 page.get_by_role('button',name='查看代码',exact=True).click();page.get_by_role('textbox',name='仿真 HTML 代码',exact=True).wait_for();page.get_by_role('button',name='Close this dialog').click()
 page.evaluate("""()=>{const original=window.fetch;window.streamAborted=false;window.fetch=(url,options)=>String(url).endsWith('/simulate-stream')?new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>{window.streamAborted=true;reject(new DOMException('aborted','AbortError'))})):original(url,options)}""")
 page.get_by_role('button',name='重新生成',exact=True).click();page.get_by_text('理解原理 → 构建方程与画布 → 渲染交互',exact=True).wait_for()
 page.get_by_role('button',name='← 退出实验',exact=True).click();page.wait_for_url('**/college/practice');assert page.evaluate('window.streamAborted');assert page.locator('.sidebar').is_visible()
 assert '霍尔' in page.get_by_label('实验名称（选填）',exact=True).input_value()
 page.goto(BASE+'/app/college/opps');page.get_by_role('textbox',name='官网通知链接',exact=True).fill('https://college.example/list.htm');page.get_by_role('button',name='抓取正文',exact=True).click()
 page.locator('.notice-list li').first.wait_for();assert page.locator('.notice-list li').count()==3
 assert page.get_by_role('textbox',name='通知原文',exact=True).input_value()==''
 page.locator('.notice-list button').first.click();page.get_by_text('已成功抓取并填入',exact=False).wait_for()
 assert page.get_by_role('textbox',name='通知原文',exact=True).input_value()==BODY
 assert page.get_by_role('textbox',name='通知原文',exact=True).evaluate('e=>e===document.activeElement')
 page.get_by_role('button',name=re.compile('02 理清单')).click();fetch_mode[0]='fail';page.get_by_role('button',name='抓取正文',exact=True).click()
 page.get_by_text('抓取失败，请去下方',exact=False).wait_for();page.get_by_role('button',name='前往下方提交 ↓',exact=True).click()
 assert page.get_by_role('textbox',name='通知原文',exact=True).is_visible()
 assert page.get_by_role('textbox',name='通知原文',exact=True).evaluate('e=>e===document.activeElement')
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(350);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 assert not errors,errors
 print('PASS: six prompts, fast-only request, full-width sandbox, notes/tutor drawers, snapshots/export, stream abort/exit/sidebar restore, list-to-detail-to-input, failure focus, mobile overflow (fixture APIs)')
 b.close()

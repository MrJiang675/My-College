"""Flagship visual checks; fixture APIs only. Vite on :15173 and Edge required."""
import json,time,os
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
BASE=os.environ.get('ARGUS_UI_BASE','http://127.0.0.1:15179');ROOT=Path(__file__).resolve().parents[1]
active_path=['/']
USER={'userId':77,'userCode':'visual_fixture','displayName':'界面核验','systemRole':'USER','mustChangePassword':False,'passwordEnabled':False}
paths=['/','/login','/app/college','/app/college/learn','/app/college/practice','/app/college/opps','/app/groups','/app/college/career','/app/college/mock-interview']
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];warnings=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:warnings.append(m.text) if m.type=='warning' and ('Failed to resolve component' in m.text or 'Invalid prop' in m.text) else None)
 def mock(route):
  path=urlparse(route.request.url).path.removeprefix('/api')
  if path=='/auth/refresh' and active_path[0] in ['/','/login']:route.fulfill(status=401,json={'success':False,'message':'fixture unauthenticated'});return
  if path=='/auth/refresh':data={'accessToken':'ui-fixture','currentUser':USER}
  elif path=='/auth/me':data=USER
  elif path=='/groups/my':data={'ownedGroups':[],'joinedGroups':[],'pendingInvitations':[]}
  elif path=='/college/workspace':data={'revision':1,'payload':json.dumps({'school':'示例大学','dept':'工程学院','major':'通用课程','grade':'大二','entries':[],'pages':{}})}
  elif path.startswith('/groups'):data=[]
  else:route.abort();return
  route.fulfill(json={'success':True,'data':data})
 page.route(BASE+'/api/**',mock)
 samples=[]
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1000})
  for theme in ['light','dark']:
   page.goto(BASE+'/');page.evaluate("v=>{localStorage.setItem('argus-theme',v);document.documentElement.dataset.theme=v;document.documentElement.classList.toggle('dark',v==='dark')}",theme)
   for path in paths:
    active_path[0]=path
    page.goto(BASE+path);page.wait_for_selector('.hero,.login-page,.main-content');page.wait_for_timeout(650)
    if page.get_by_role('button',name='开始使用',exact=True).is_visible():page.get_by_role('button',name='开始使用',exact=True).click();page.wait_for_timeout(250)
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,theme,path,page.evaluate('document.documentElement.scrollWidth'))
    if path.startswith('/app/'):
     assert page.locator('.page-hero-banner').count()>0,(path,'missing unified hero')
     bg=page.locator('.sidebar').evaluate('e=>getComputedStyle(e).backgroundImage');assert 'gradient' in bg
    if path=='/':assert page.locator('.preview-window').count()==1;assert '界面示意' in page.locator('.preview-window').inner_text()
    if path=='/login':assert page.get_by_text('先试试免登录模拟实验',exact=False).count()==0
    if width==1440 and path in ['/','/login','/app/college','/app/college/learn','/app/college/practice']:
     file='flagship-'+({'/':'home','/login':'login','/app/college':'overview','/app/college/learn':'learn','/app/college/practice':'practice'}[path])+'-'+theme+'.png'
     page.screenshot(path=str(ROOT/'docs'/file),full_page=True)
    samples.append([width,theme,path])
 active_path[0]='/'
 page.emulate_media(reduced_motion='reduce');page.goto(BASE+'/');page.wait_for_timeout(300)
 assert page.locator('.aurora-glow').first.evaluate("e=>getComputedStyle(e).animationName")=='none'
 assert not errors,errors
 assert not warnings,warnings
 print('PASS',len(samples),'page/theme/viewport checks, dark sidebar, hero coverage, honest preview, reduced motion, no component warnings or horizontal overflow')
 b.close()

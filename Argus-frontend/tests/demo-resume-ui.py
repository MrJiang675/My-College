"""Resume-token UI lifecycle with test-only auth fixtures; never real credentials."""
import json,re,time
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:15173'
USER={'userId':31,'userCode':'demo_guest_'+'a'*32,'displayName':'演示账号','systemRole':'USER','mustChangePassword':False,'passwordEnabled':False}
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge')
 for mode in ['resume','replace','expire']:
  page=b.new_page();calls=[]
  page.add_init_script("localStorage.setItem('demoResumeToken','"+'a'*43+"');localStorage.setItem('demoLogoutAt',String(Date.now()-"+('121000' if mode=='expire' else '3000')+"))")
  def mock(route):
   path=urlparse(route.request.url).path.removeprefix('/api')
   if path=='/auth/refresh':route.fulfill(status=401,json={'success':False,'message':'test unauthenticated'});return
   if path in ['/auth/demo-guest','/auth/demo-guest/resume']:
    calls.append((path,route.request.post_data_json));data={'accessToken':'ui-fixture','currentUser':USER,'demoResumeToken':'b'*43}
   elif path=='/groups/my':data={'ownedGroups':[],'joinedGroups':[],'pendingInvitations':[]}
   elif path=='/college/workspace':data={'revision':1,'payload':json.dumps({'school':'示例大学','major':'通用课程','dept':'工程学院','grade':'大二','entries':[],'pages':{}})}
   else:route.abort();return
   route.fulfill(json={'success':True,'data':data})
  page.route(BASE+'/api/**',mock);page.goto(BASE+'/login')
  fresh=page.get_by_role('button',name='开启新演示（评委快速登录）',exact=True);fresh.wait_for()
  if mode=='expire':
   assert page.get_by_role('button',name=re.compile('继续上次演示')).count()==0
   assert page.evaluate("localStorage.getItem('demoResumeToken')") is None
  else:
   cont=page.get_by_role('button',name=re.compile('继续上次演示'));cont.wait_for();first=cont.inner_text();page.wait_for_timeout(1200);assert cont.inner_text()!=first
   (cont if mode=='resume' else fresh).click();page.wait_for_url('**/app/college*')
   expected='/auth/demo-guest/resume' if mode=='resume' else '/auth/demo-guest'
   assert calls[0][0]==expected
   assert calls[0][1]['resumeToken' if mode=='resume' else 'previousResumeToken']=='a'*43
   assert page.evaluate("localStorage.getItem('demoResumeToken')")=='b'*43
   assert page.evaluate("localStorage.getItem('demoLogoutAt')") is None
  page.close()
 print('PASS: live countdown, resume same-token request, replace previous-token request, rotated token storage, deadline expiry (fixture APIs)')
 b.close()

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
 reports=[]
 for theme in ['light','dark']:
  for path in paths:
   active_path[0]=path
   page.goto(BASE+path);page.wait_for_selector('.hero,.login-page,.main-content');page.evaluate("v=>{document.documentElement.dataset.theme=v;document.documentElement.classList.toggle('dark',v==='dark')}",theme);page.wait_for_timeout(600)
   if page.get_by_role('button',name='开始使用',exact=True).is_visible():page.get_by_role('button',name='开始使用',exact=True).click();page.wait_for_timeout(200)
   result=page.evaluate("""() => {
 const c=document.createElement('canvas');c.width=c.height=1;const ctx=c.getContext('2d'),cache=new Map();const rgb=s=>{if(cache.has(s))return cache.get(s);ctx.clearRect(0,0,1,1);ctx.fillStyle=s;ctx.fillRect(0,0,1,1);let v=[...ctx.getImageData(0,0,1,1).data];v[3]/=255;cache.set(s,v);return v};
 const over=(c,b)=>{const a=c[3]??1;return c.slice(0,3).map((n,i)=>n*a+b[i]*(1-a))};
 const lum=c=>c.map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4}).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
 let failures=[],checked=0;const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 while(walk.nextNode()){
  const node=walk.currentNode,e=node.parentElement,text=node.textContent.trim();if(!text||!e||e.closest('svg,script,style,[disabled],[aria-disabled="true"]'))continue;
  const rect=e.getBoundingClientRect(),st=getComputedStyle(e);if(!rect.width||!rect.height||st.visibility!=='visible'||Number(st.opacity)<.5)continue;
  let chain=[],p=e;while(p){chain.unshift(p);p=p.parentElement}let bg=[255,255,255],hidden=false;
  for(const item of chain){const cs=getComputedStyle(item);if(cs.display==='none'||Number(cs.opacity)<.5){hidden=true;break}
   if(item.matches('.hero,.page-hero-banner,.login-brand,.cta-card,.home-hero'))bg=[17,75,89];
   if(item.matches('.sidebar,.footer'))bg=[13,43,54];
   if(!item.matches('.hero,.page-hero-banner,.login-brand,.cta-card,.home-hero,.sidebar,.footer'))bg=over(rgb(cs.backgroundColor),bg);
   if(item.matches('.shimmer-button'))bg=[11,129,118];
  }
  if(hidden)continue;const fg=over(rgb(st.color),bg),a=lum(fg),b=lum(bg),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);checked++;
  if(ratio<4.49)failures.push({text:text.slice(0,50),class:e.className,ratio:Math.round(ratio*100)/100,color:st.color,bg});
 }
 return {checked,failures};
}""")
   reports.append({'theme':theme,'path':path,**result})
   print(theme,path,'checked',result['checked'],'failures',len(result['failures']),flush=True)
 (ROOT/'docs/flagship-contrast-report.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf-8')
 b.close()


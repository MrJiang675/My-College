"""Frontend-only visual regression. Vite :15173; built preview :15175. No live credentials."""
import json,re
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/gewu-visual';OUT.mkdir(parents=True,exist_ok=True)
USER={'userId':1,'userCode':'ui_fixture','displayName':'界面测试用户','systemRole':'USER','mustChangePassword':False,'passwordEnabled':True}
STATE={'school':'南京工程学院','dept':'数理学院','major':'数学与应用数学','grade':'大三','pages':{},'entries':[{'id':'ui1','project':'界面测试经历','text':'仅用于自动化测试的项目贡献','source':'本地测试样例'}],'snapshots':[],'track':'实习'}
contrast_js=r"""() => {
 const rgba=s=>{let v=(s.match(/[\d.]+/g)||[]).map(Number);if(s.startsWith('color(srgb'))v=v.map((x,i)=>i<3?x*255:x);return v};
 const blend=(f,b)=>{const a=f[3]??1;return f.slice(0,3).map((v,i)=>v*a+b[i]*(1-a))};
 const lum=c=>c.map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4}).reduce((n,v,i)=>n+v*[.2126,.7152,.0722][i],0);
 const out=[];
 for(const e of document.querySelectorAll('button')){const s=getComputedStyle(e),r=e.getBoundingClientRect();if(!r.width||!r.height||e.disabled||+s.opacity<.8||r.top>innerHeight||r.bottom<0||!e.innerText.trim())continue;
 let bg=[255,255,255],layers=[];for(let p=e;p;p=p.parentElement)layers.push(rgba(getComputedStyle(p).backgroundColor));for(const layer of layers.reverse())bg=blend(layer,bg);
 const fg=blend(rgba(s.color),bg),ratio=(Math.max(lum(fg),lum(bg))+.05)/(Math.min(lum(fg),lum(bg))+.05);
 if(ratio<4.49)out.push({text:e.innerText.trim().slice(0,28),class:e.className,ratio:+ratio.toFixed(2),color:s.color,bg:getComputedStyle(e).backgroundColor});}
 return out;
}"""
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge');results=[];contrast=[];errors=[]
    page=b.new_page(viewport={'width':1440,'height':1000});page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('http://127.0.0.1:15175/api/**',lambda r:r.abort())
    paths=['/','/login','/preview?module=learn','/preview?module=practice','/preview?module=opps','/preview?module=career','/preview?module=experience','/preview/practice/lab?modelId=rc','/missing-gewu-page']
    def inspect(path,width,theme,label):
        page.wait_for_timeout(300)
        print('CHECK',path,width,theme,flush=True)
        assert not errors,errors
        assert len(page.locator('body').inner_text())>60,(path,'empty page')
        assert '格物问津' in page.title(),(path,page.title())
        assert not re.search(r'Argus|ARGUS|数据洞察中心|进入我的大学|企业级 RAG',page.locator('body').inner_text()),path
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width,theme,'overflow')
        assert not page.evaluate("Array.from(document.querySelectorAll('body *')).filter(e=>{const r=e.getBoundingClientRect();return getComputedStyle(e).position==='fixed'&&r.width&&r.height&&r.bottom>innerHeight-56&&r.right>innerWidth-160&&r.left<innerWidth&&r.top<innerHeight}).map(e=>e.className)"),(path,'reserved bottom corner')
        contrast.extend([dict(x,path=path,width=width,theme=theme) for x in page.evaluate(contrast_js)])
        results.append({'path':path,'width':width,'theme':theme,'result':'PASS'})
        (OUT/'checks.json').write_text(json.dumps({'checks':results,'contrast_findings':contrast,'runtime_errors':errors},ensure_ascii=False,indent=2),encoding='utf-8')
        if (width==1440 and theme=='浅色' and path in ['/','/login','/app/college/mock-interview','/app/groups','/app/documents']) or (width==390 and theme=='深色' and path in ['/','/preview?module=learn','/app/college/mock-interview']):
            if path=='/':
                page.evaluate("document.querySelectorAll('.scroll-reveal').forEach(e=>e.classList.add('is-visible'))")
                page.wait_for_timeout(500)
            page.screenshot(path=str(OUT/f'{label}-{width}-{theme}.png'),full_page=True)
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':1000})
        for i,path in enumerate(paths):
            page.goto('http://127.0.0.1:15175'+path)
            for theme in ['浅色','深色']:
                toggle=page.get_by_role('button',name='切换到'+theme+'模式',exact=True).first
                if toggle.count():toggle.click()
                inspect(path,width,theme,'public-'+str(i))
    page.goto('http://127.0.0.1:15175/login');page.get_by_role('button',name='评委免密一键体验（3 秒直达）',exact=True).click();page.wait_for_url('**/preview?module=practice&offline=1')
    for model in ['rc','beam','normal','damped','projectile','power','binomial']:
        page.goto('http://127.0.0.1:15175/preview/practice/lab?modelId='+model);page.locator('#experiment-workspace').wait_for();assert '/login' not in page.url
    page.emulate_media(reduced_motion='reduce');page.goto('http://127.0.0.1:15175/')
    assert page.locator('.shimmer-button').evaluate('e=>getComputedStyle(e,"::before").animationName')=='none'
    assert page.locator('.blur-reveal>span').first.evaluate('e=>getComputedStyle(e).opacity')=='1'
    page.emulate_media(reduced_motion='no-preference')
    def mock(route):
        path=urlparse(route.request.url).path.removeprefix('/api')
        data=None
        if path in ['/auth/refresh','/auth/demo-guest']:data={'accessToken':'ui-test-session','currentUser':USER}
        elif path=='/auth/me':data=USER
        elif path=='/college/workspace':data={'revision':1,'payload':json.dumps(STATE,ensure_ascii=False)}
        elif path=='/groups/my':data={'ownedGroups':[{'groupId':1,'groupCode':'UI-TEST','groupName':'界面测试课程组','description':'仅供本地界面验收','createdAt':'2026-11-29T00:00:00'}],'joinedGroups':[],'pendingInvitations':[]}
        elif path=='/groups/collaboration':data=[{'groupId':1,'memberCount':1,'documentCount':0,'readyCount':0,'pendingRequestCount':0}]
        elif path=='/documents':data=[]
        elif path=='/assistant/sessions':route.fulfill(json=[]);return
        elif '/join-requests' in path or '/invitations/' in path or '/members' in path:data=[]
        else:route.abort();return
        route.fulfill(json={'success':True,'data':data,'message':None})
    page.route('http://127.0.0.1:15173/api/**',mock)
    apppaths=['/app/college','/app/college/learn','/app/college/practice','/app/college/opps','/app/college/career','/app/college/mock-interview','/app/groups','/app/documents','/app/intelligent?mode=knowledge','/app/intelligent?mode=assistant','/app/settings']
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':1000})
        for i,path in enumerate(apppaths):
            page.goto('http://127.0.0.1:15173'+path);page.locator('.sidebar-brand__title').wait_for(state='attached')
            if page.get_by_role('button',name='不再提示',exact=True).is_visible():page.get_by_role('button',name='不再提示',exact=True).click()
            for theme in ['浅色','深色']:
                page.get_by_role('button',name='切换到'+theme+'模式',exact=True).first.click()
                inspect(path,width,theme,'app-'+str(i))
    USER['systemRole']='ADMIN'
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':1000})
        for i,path in enumerate(['/app/admin/users','/app/admin/metrics']):
            page.goto('http://127.0.0.1:15173'+path);page.locator('.sidebar-brand__title').wait_for(state='attached')
            for theme in ['浅色','深色']:
                page.get_by_role('button',name='切换到'+theme+'模式',exact=True).first.click()
                inspect(path,width,theme,'admin-'+str(i))
    assert not errors,errors
    (OUT/'checks.json').write_text(json.dumps({'checks':results,'contrast_findings':contrast,'runtime_errors':errors},ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS',len(results),'viewport/theme checks, 7 public labs, reduced motion, offline fallback, no runtime errors')
    print('CONTRAST',json.dumps(contrast,ensure_ascii=False))
    assert not contrast,contrast
    b.close()

"""Transport and UI regression using mock SSE/HTTP only; Vite must run on 15173."""
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
import json
BASE='http://127.0.0.1:15173'
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge');page=b.new_page(viewport={'width':1440,'height':1000});page.goto(BASE+'/preview?module=practice')
 result=page.evaluate(r"""async()=>{
 const {simulateStream}=await import('/src/api/simulation.ts'); const original=window.fetch; const result={};
 const run=async(label,fetcher,limit=1000)=>{window.fetch=fetcher;const events=[];try{await simulateStream({simulationGoal:'test',reasoningMode:'fast'},'ui-fixture',e=>events.push(e),new AbortController().signal,limit);result[label]=events}catch(e){result[label]=e.message}};
 try{
 await run('http502',async()=>new Response('<html>bad gateway</html>',{status:502,headers:{'Content-Type':'text/html'}}));
 await run('http403',async()=>new Response(JSON.stringify({message:'权限不足，请登录'}),{status:403,headers:{'Content-Type':'application/json'}}));
 await run('invalid',async()=>new Response('event: delta\ndata: nope\n\n',{headers:{'Content-Type':'text/event-stream'}}));
 await run('early',async()=>new Response('event: status\ndata: {"message":"waiting"}\n\n',{headers:{'Content-Type':'text/event-stream'}}));
 const bytes=new TextEncoder().encode('event: status\r\ndata: {"message":"正在推导"}\r\n\r\nevent: delta\ndata: {"receivedChars":10}\n\nevent: done\ndata: {"html":"<svg></svg>"}\n\n');
 await run('success',async()=>new Response(new ReadableStream({start(c){for(let i=0;i<bytes.length;i+=3)c.enqueue(bytes.slice(i,i+3));c.close()}}),{headers:{'Content-Type':'text/event-stream'}}));
 await run('timeout',async(url,options)=>new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(new DOMException('aborted','AbortError')))),30);
 } finally {window.fetch=original}return result;
 }""")
 assert 'HTTP 502' in result['http502'];assert 'HTTP 403' in result['http403'] and '权限不足' in result['http403'];assert '格式异常' in result['invalid'];assert '提前中断' in result['early'];assert '超时' in result['timeout'];assert [e['event'] for e in result['success']]==['status','delta','done'];assert result['success'][0]['data']['message']=='正在推导'
 page.get_by_role('button',name='生成模拟实验 →',exact=True).click();page.get_by_role('alert').wait_for();assert page.get_by_role('alert').bounding_box()['y']<1000
 session_token=['ui-fixture']
 user={'userId':1,'userCode':'ui_fixture','displayName':'测试用户','systemRole':'USER','mustChangePassword':False,'passwordEnabled':True};calls=[]
 def mock(route):
  path=urlparse(route.request.url).path.removeprefix('/api')
  if path=='/auth/refresh':data={'accessToken':session_token[0],'currentUser':user}
  elif path=='/auth/me':data=user
  elif path=='/groups/my':data={'ownedGroups':[],'joinedGroups':[],'pendingInvitations':[]}
  elif path=='/college/workspace':data={'revision':1,'payload':'{}'}
  elif path=='/college/practice/simulate-stream':
   calls.append(route.request.post_data_json)
   if len(calls)==1:body='event: status\ndata: {"message":"正在推导实验方程"}\n\nevent: error\ndata: {"message":"账户余额不足（HTTP 402）"}\n\n'
   else:body='event: delta\ndata: {"receivedChars":80}\n\nevent: done\ndata: '+json.dumps({'title':'霍尔实验','summary':'测试模拟结果','html':'<html><svg><text x="20" y="20">模拟画布</text></svg></html>','usedModel':'fixture-selected-model','reasoningMode':'fast'},ensure_ascii=False)+'\n\n'
   route.fulfill(status=200,content_type='text/event-stream',body=body);return
  else:route.abort();return
  route.fulfill(json={'success':True,'data':data,'message':None})
 page.route(BASE+'/api/**',mock);page.goto(BASE+'/app/college/practice?modelId=rc')
 page.get_by_placeholder('例如：展示可拖动探头和电流滑块的磁场动态分布，实时显示磁感应强度并支持记录数据点…',exact=True).fill('霍尔效应测螺线管磁场')
 page.get_by_role('button',name='生成模拟实验 →',exact=True).click();page.wait_for_url('**/app/college/practice/lab');page.get_by_role('alert').wait_for();assert 'HTTP 402' in page.get_by_role('alert').inner_text()
 for name in ['重试生成','← 退出实验']:page.get_by_role('button',name=name,exact=True).wait_for()
 page.get_by_role('button',name='重试生成',exact=True).click();page.locator('iframe').wait_for();page.get_by_text('实验原理摘要与继续微调',exact=True).click();page.get_by_text('fixture-selected-model',exact=False).wait_for();assert len(calls)==2
 assert page.locator('iframe').get_attribute('sandbox')=='allow-scripts'
 session_token[0]='local-demo-token'
 page.goto(BASE+'/app/college/practice')
 page.get_by_placeholder('例如：展示可拖动探头和电流滑块的磁场动态分布，实时显示磁感应强度并支持记录数据点…',exact=True).fill('离线身份不得调用AI')
 page.get_by_role('button',name='生成模拟实验 →',exact=True).click()
 page.get_by_text('请先登录或使用评委快速登录',exact=False).wait_for()
 assert '/practice/lab' not in page.url and len(calls)==2
 print('PASS HTTP status, invalid SSE, split UTF8, early close, timeout, visible validation, clean query, diagnostic retry and rendered sandbox')
 b.close()

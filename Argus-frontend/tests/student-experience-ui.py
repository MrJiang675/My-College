"""Local Edge regression; fixtures test wiring, not real model/network output."""
import json,re,time
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:15173'
USER={'userId':31,'userCode':'demo_guest_'+'a'*32,'displayName':'演示账号','systemRole':'USER','mustChangePassword':False,'passwordEnabled':False}
STATE={'school':'示例大学','dept':'工程学院','major':'通用课程','grade':'大二','entries':[], 'pages':{},'track':'实习'}
requests=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge');page=b.new_page(viewport={'width':1440,'height':1000});errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 def mock(route):
  path=urlparse(route.request.url).path.removeprefix('/api');body=route.request.post_data_json if route.request.post_data else None
  requests.append((path,body))
  if path=='/auth/refresh':data={'accessToken':'ui-fixture','currentUser':USER}
  elif path=='/auth/me':data=USER
  elif path=='/groups/my':data={'ownedGroups':[],'joinedGroups':[],'pendingInvitations':[]}
  elif path=='/college/workspace':
   if route.request.method=='PUT':STATE.update(body['state']);data=body['revision']+1
   else:data={'revision':1,'payload':json.dumps(STATE)}
  elif path=='/college/reading':data={'answer':'通用概念说明：请核对连续和可导条件。检验题1与检验题2。','quotes':[]}
  elif path=='/college/career':data={'answer':'## 匹配亮点\n有课程基础（自述待核实）。\n\n## 核心短板\n补充量化记录。\n\n## 3条行动\n- 记录基线\n- 复盘项目\n- 练习表达','quotes':[]}
  elif path=='/college/interview/generate':data={'questions':[{'id':str(i),'index':i,'category':'背景追问','question':'背景追问'+str(i),'focusPoint':'核实贡献'} for i in range(1,6)]}
  elif path=='/college/notices/fetch-url':data={'url':'https://www.example.edu.cn/','title':'高校门户','publishedAt':'需核实','body':'公开通知正文测试'*20}
  else:route.abort();return
  route.fulfill(json={'success':True,'data':data,'message':None})
 page.route(BASE+'/api/**',mock)
 page.goto(BASE+'/app/college/learn');page.locator('.profile-card').wait_for()
 assert '已为演示账号预填' in page.locator('.profile-card').inner_text()
 page.get_by_role('button',name='收起',exact=True).click();page.reload();page.get_by_role('button',name='使用引导',exact=True).wait_for();assert page.locator('.profile-card').count()==0
 assert page.locator('.module-guide-header__actions button').count()==3
 page.get_by_role('button',name='使用引导',exact=True).click();page.get_by_text('学习助手 · 使用说明与能力边界',exact=True).wait_for();page.get_by_role('button',name='开始使用',exact=True).click()
 page.locator('.profile-status').click()
 school=page.get_by_role('combobox',name='学校',exact=True)
 school.fill('南京工程');page.locator('.school-name').filter(has_text=re.compile('^南京工程学院$')).click()
 school.fill('清华大学');page.locator('.school-name').filter(has_text=re.compile('^清华大学$')).click()
 # Global search ignores current province, custom names remain possible.
 school.fill('海外自定义测试大学');school.press('Enter');assert '海外自定义测试大学' in page.locator('.profile-card').inner_text()
 page.get_by_role('button',name='保存档案',exact=True).click()
 for title,keyword in [('微积分 · 拉格朗日中值定理讲义','闭区间'),('大学物理 · 阻尼简谐振动讲义','阻尼'),('经济学 · 需求价格弹性讲义','弹性'),('法学 · 合同成立与生效要件讲义','合同')]:
  page.get_by_role('button',name=title,exact=True).click();assert keyword in page.get_by_role('textbox',name='材料原文',exact=True).input_value()
 page.get_by_role('textbox',name='材料原文',exact=True).fill('中值定理')
 page.get_by_text('你当前输入的是主题关键词',exact=False).wait_for()
 page.get_by_role('textbox',name='给助手的任务',exact=True).fill('请解释中值定理并提出两个检验题')
 page.get_by_role('button',name='开始辅导 →',exact=True).click()
 page.get_by_text('通用概念说明：',exact=False).first.wait_for();assert '以上为通用知识讲解' in page.locator('body').inner_text()
 page.goto(BASE+'/app/college/career');page.get_by_role('button',name='评委示例：一键填入大三学生示范简历',exact=True).click()
 assert not page.locator('details').filter(has=page.locator('summary',has_text='高级选项')).get_attribute('open')
 page.get_by_role('button',name='立即 AI 能力对标',exact=True).click();page.get_by_text('有课程基础（自述待核实）',exact=False).first.wait_for()
 career=[v for k,v in requests if k=='/college/career'][-1];assert '内置示例' in career['source'] and '数据分析实习' in career['question']
 page.get_by_role('button',name='直接开始模拟面试 →',exact=True).click();page.get_by_role('heading',name='背景追问1',exact=True).wait_for()
 interview=[v for k,v in requests if k=='/college/interview/generate'][-1];assert '内置示例' in interview['resumeText']
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':950});page.goto(BASE+'/app/college/career');page.get_by_role('button',name='立即 AI 能力对标',exact=True).wait_for();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 assert not errors,errors
 print('PASS: demo first-entry profile/session dismissal, global/custom university, four substantive notes, short-topic fallback, quick career API, interview background/auto-start, 1440/390 overflow (fixture APIs)')
 b.close()

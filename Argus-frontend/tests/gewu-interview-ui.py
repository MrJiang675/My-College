"""Interview UI + actual response rendering, with local test-only API fixtures."""
import json
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:15173'
USER={'userId':1,'userCode':'ui_fixture','displayName':'界面测试用户','systemRole':'USER','mustChangePassword':False,'passwordEnabled':True}
QUESTIONS=[{'id':str(i),'index':i,'category':'证据与个人贡献','question':f'测试问题{i}：你提供什么证据？','focusPoint':'区分个人贡献与团队成果','targetWeakness':'原始证明是否充分'} for i in range(1,6)]
REPORT={'overallScore':78,'summaryLevel':'测试接口返回的练习结果','dimensions':[{'name':'证据表达','score':78}],'questionFeedbacks':[{'score':78,'strengths':'明确个人职责','weaknesses':'补充量化依据','followUpHint':'你的基线是什么？','improvedAnswerSample':'补齐原始记录'} for _ in range(5)],'actionableAdvice':['核对自己的原始记录']}
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
 def mock(route):
  path=urlparse(route.request.url).path.removeprefix('/api')
  if path=='/auth/refresh':data={'accessToken':'ui-test-session','currentUser':USER}
  elif path=='/auth/me':data=USER
  elif path=='/groups/my':data={'ownedGroups':[],'joinedGroups':[],'pendingInvitations':[]}
  elif path=='/college/workspace':data={'revision':1,'payload':json.dumps({'entries':[],'pages':{},'school':'南京工程学院','dept':'数理学院','major':'数学与应用数学','grade':'大三'})}
  elif path=='/college/interview/generate':data={'questions':QUESTIONS}
  elif path=='/college/interview/evaluate':data=REPORT
  else:route.abort();return
  route.fulfill(json={'success':True,'data':data,'message':None})
 page.route(BASE+'/api/**',mock);page.goto(BASE+'/app/college/mock-interview')
 page.get_by_role('button',name='载入典型大学生简历示例',exact=True).click()
 page.get_by_role('button',name='生成 5 道面试题',exact=True).click()
 page.get_by_role('heading',name=QUESTIONS[0]['question'],exact=True).wait_for()
 assert '区分个人贡献与团队成果' in page.locator('.interview-context').inner_text()
 assert '评分在提交作答后' in page.locator('.interview-context').inner_text()
 page.get_by_role('textbox',name='我的回答',exact=True).fill('我负责核对数据，原始记录可证明我的个人贡献。')
 page.get_by_role('button',name='提交答卷，生成 AI 评分与建议',exact=True).click()
 page.get_by_text('测试接口返回的练习结果',exact=False).first.wait_for()
 assert '78 / 100' in page.locator('.interview-context').inner_text()
 with page.expect_download() as download:
  page.get_by_role('button',name='导出复盘 Markdown',exact=True).click()
 assert download.value.suggested_filename=='格物问津-模拟面试复盘.md'
 assert not errors,errors
 print('PASS interview generation, contextual dimension, response-backed score, branded export (mock API only)')
 b.close()

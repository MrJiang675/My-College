"""Requires local Vite on :15173 and Python Playwright + Edge. No backend needed."""
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:15173'
with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge')
    page = browser.new_page(viewport={'width':1440,'height':1000})
    errors=[]
    page.on('pageerror', lambda e:errors.append(str(e)))
    page.route(BASE+'/api/**',lambda route:route.abort())
    page.goto(BASE+'/login')
    page.get_by_role('button',name='开启新演示（评委快速登录）',exact=True).click()
    page.wait_for_url('**/preview?module=practice&offline=1')
    assert page.locator('nav a.active').inner_text()=='模拟实验'
    for model in ['rc','beam','normal','damped','projectile','power','binomial']:
        page.goto(BASE+'/preview/practice/lab?modelId='+model)
        page.locator('#experiment-workspace').wait_for()
        assert '/login' not in page.url
    page.goto(BASE+'/preview/practice/lab?modelId=rc')
    controls=page.locator('#practice-variable-controls input[type=number]')
    controls.first.wait_for()
    page.get_by_role('button',name='保存快照',exact=True).click()
    controls.first.fill('24'); controls.first.press('Tab')
    page.get_by_role('button',name='保存快照',exact=True).click()
    assert page.get_by_role('combobox',name='方案 B',exact=True).locator('option').count()==2
    page.get_by_label('实验猜想',exact=False).fill('调大电阻，充电应更慢')
    page.reload();page.get_by_label('实验猜想',exact=False).wait_for()
    assert page.get_by_label('实验猜想',exact=False).input_value()=='调大电阻，充电应更慢'
    page.get_by_role('button',name='AI 实验助教',exact=True).click()
    page.get_by_role('button',name='解释当前曲线变化背后的公式',exact=True).click()
    page.get_by_text('离线原理说明（未调用 AI）',exact=False).wait_for()
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':900})
        for path in ['/','/login','/preview?module=learn','/preview?module=practice','/preview/practice/lab?modelId=rc']:
            page.goto(BASE+path)
            page.wait_for_timeout(400)
            for theme in ['light','dark']:
                page.get_by_role('button',name='切换到'+('浅色' if theme=='light' else '深色')+'模式',exact=True).first.click()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),(width,path,theme)
                assert page.get_by_role('button',name='切换到'+('浅色' if theme=='light' else '深色')+'模式',exact=True).first.get_attribute('aria-pressed')=='true'
    page.set_viewport_size({'width':1440,'height':1000})
    page.goto(BASE+'/preview?module=learn')
    page.get_by_role('button',name='填写校园档案 ✎',exact=True).click()
    for field,value in [('学校','南京工程学院'),('学院','计算机工程学院'),('专业','软件工程'),('年级','大三')]:
        box=page.get_by_role('combobox',name=field,exact=True);box.locator('xpath=ancestor::div[contains(@class,"el-select__wrapper")]').click()
        if field!='年级':box.fill(value)
        (page.get_by_role('option').filter(has=page.locator('.school-name').filter(has_text='南京工程学院')) if field=='学校' else page.get_by_role('option',name=value,exact=True)).click()
    page.get_by_role('button',name='保存档案',exact=True).click()
    page.get_by_role('button',name='南京工程学院 · 软件工程 · 大三 ✎',exact=True).wait_for()
    page.goto(BASE+'/')
    assert '企业级 RAG' not in page.locator('body').inner_text()
    assert 'REST API' not in page.locator('body').inner_text()
    page.locator('.btn-cta-primary').click()
    page.get_by_role('dialog').wait_for()
    assert page.get_by_role('dialog').evaluate('e=>!e.closest(".home")')
    assert not errors,errors
    print('PASS offline fallback, 7 public labs, snapshots, notes, tutor, profile, modal and 1440/390 light/dark overflow')
    browser.close()

"""Run Vite on :15173, then python tests/campus-profile-ui.py (Playwright + Edge)."""
import json
import re
import time
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:15173'
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge')
    page=browser.new_page(viewport={'width':1440,'height':1000})
    errors=[]; timings=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route(BASE+'/api/**',lambda r:r.abort())
    page.goto(BASE+'/preview?module=learn')
    page.get_by_role('button',name='填写校园档案 ✎',exact=True).click()
    school=page.get_by_role('combobox',name='学校',exact=True)
    def open_select(box):
        if box.get_attribute('aria-expanded')!='true':
            box.locator('xpath=ancestor::div[contains(@class,"el-select__wrapper")]').click()
        page.locator('[id="'+box.get_attribute('aria-controls')+'"]').wait_for()
        page.wait_for_timeout(250)
    open_select(school)
    page.get_by_text('共收录 1412 所本科院校',exact=False).wait_for()
    visible=page.locator('.el-popper.campus-profile-select-popper:visible')
    assert visible.get_by_role('option').count()<=60
    for name in ['南京工程学院','清华大学','深圳大学','兰州理工大学','内蒙古大学']:
        start=time.perf_counter();school.fill(name)
        page.get_by_role('option').filter(has=page.locator('.school-name').filter(has_text=re.compile('^'+re.escape(name)+'$'))).wait_for()
        timings.append(round((time.perf_counter()-start)*1000))
        page.get_by_role('option').filter(has=page.locator('.school-name').filter(has_text=re.compile('^'+re.escape(name)+'$'))).click()
        assert school.input_value()=='' or page.locator('.profile-card').inner_text().find(name)>=0
        open_select(school)
    school.fill('江苏')
    page.wait_for_timeout(400)
    assert 0<visible.locator('.school-name').count()<=80
    assert all('江苏省' in text for text in visible.get_by_role('option').filter(has=page.locator('.school-province',has_text='江苏省')).all_inner_texts())
    school.fill('海外自定义测试大学');school.press('Enter')
    assert '海外自定义测试大学' in page.locator('.profile-card').inner_text()
    open_select(school);school.fill('南京工程学院');page.get_by_role('option').filter(has=page.locator('.school-name').filter(has_text=re.compile('^南京工程学院$'))).click()
    for field,value in [('学院','计算机工程学院'),('专业','数学与应用数学'),('年级','大五')]:
        box=page.get_by_role('combobox',name=field,exact=True);open_select(box);box.fill(value)
        page.get_by_role('option',name=value,exact=True).click()
    for field,value in [('学院','测试自定义跨学科学院'),('专业','测试自定义跨学科专业')]:
        box=page.get_by_role('combobox',name=field,exact=True);open_select(box);box.fill(value);box.press('Enter')
        assert value in page.locator('.profile-card').inner_text()
    for field,value in [('学院','计算机工程学院'),('专业','数学与应用数学')]:
        box=page.get_by_role('combobox',name=field,exact=True);open_select(box);box.fill(value);page.get_by_role('option',name=value,exact=True).click()
    page.get_by_role('button',name='保存档案',exact=True).click()
    summary=page.get_by_role('button',name='南京工程学院 · 数学与应用数学 · 大五 ✎',exact=True)
    summary.wait_for()
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':900})
        summary.click()
        for theme in ['浅色','深色']:
            print('checking',width,theme,flush=True)
            page.get_by_role('button',name='切换到'+theme+'模式',exact=True).click()
            page.wait_for_timeout(250)
            open_select(school);school.fill('')
            page.wait_for_timeout(400)
            visible=page.locator('.el-popper.campus-profile-select-popper:visible')
            wrap=visible.locator('.el-select-dropdown__list')
            assert wrap.evaluate('e=>e.clientHeight<=260 && e.scrollHeight>e.clientHeight')
            bar=visible.locator('.el-virtual-scrollbar')
            assert bar.evaluate('e=>getComputedStyle(e).display')!='none'
            thumb=bar.locator('.el-scrollbar__thumb');rect=thumb.bounding_box()
            assert rect and rect['height']>0
            page.mouse.move(rect['x']+rect['width']/2,rect['y']+rect['height']/2)
            page.mouse.down();page.mouse.move(rect['x']+rect['width']/2,rect['y']+rect['height']/2+35,steps=8);page.mouse.up()
            assert wrap.evaluate('e=>e.scrollTop')>0
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            bounds=visible.bounding_box();assert bounds['x']>=0 and bounds['x']+bounds['width']<=width+1,bounds
            assert page.locator('.profile-card').evaluate('e=>e.clientHeight<=360')
            page.screenshot(path=str(ROOT/'docs'/f'campus-profile-{width}-{theme}.png'),full_page=True)
            school.press('Escape')
            page.wait_for_timeout(250)
        page.get_by_role('button',name='收起',exact=True).click()
    assert not errors,errors
    print(json.dumps({'result':'PASS','search_ms_with_browser_automation':timings,'tested':'5 cross-province schools, province filter, custom school, grade, save summary, scroll, 1440/390 light/dark'},ensure_ascii=False))
    browser.close()

"""Local UI regression: Vite :15173, Python Playwright + Edge. Extract API mocked."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/learning-layout';OUT.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge');page=b.new_page(viewport={'width':1440,'height':1000});errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('http://127.0.0.1:15173/api/**',lambda r:r.fulfill(json={'success':True,'data':{'extractedText':'# 测试讲义\n前提：函数连续且可导。','fileName':'test-notes.md','truncated':False}}) if r.request.url.endswith('/college/files/extract-text') else r.abort())
    page.goto('http://127.0.0.1:15173/preview?module=learn')
    page.locator('.learning-controls').wait_for()
    page.screenshot(path=str(OUT/'empty-desktop.png'),full_page=True)
    assert page.locator('.learning-modes button[aria-pressed=true]').inner_text()=='短材料精读'
    page.get_by_role('button',name='概念自测出题',exact=True).click()
    assert '自测题' in page.get_by_role('textbox',name='给助手的任务',exact=True).input_value()
    assert page.locator('.learning-modes button[aria-pressed=true]').inner_text()=='概念自测出题'
    page.get_by_role('button',name='仅载入材料',exact=True).click()
    page.locator('.material-chip').wait_for()
    assert page.locator('.context-card li').count()>0
    assert page.locator('.module-aside .sample-bar').count()==1
    page.get_by_role('button',name='粘贴文本',exact=True).click()
    source=page.get_by_role('textbox',name='材料原文',exact=True)
    assert source.input_value()
    page.get_by_role('button',name='上传文件',exact=True).click()
    page.locator('.material-uploader input[type=file]').set_input_files({'name':'test-notes.md','mimeType':'text/markdown','buffer':b'# test'})
    page.get_by_text('test-notes.md',exact=False).first.wait_for()
    page.get_by_role('button',name='粘贴文本',exact=True).click()
    assert '函数连续' in source.input_value()
    main=page.locator('.is-learning .module-main').bounding_box();side=page.locator('.is-learning .module-aside').bounding_box()
    assert side['x']>main['x']+main['width'] and 1.7<main['width']/side['width']<2
    assert page.locator('.floating-assistant').count()==0
    assert page.locator('.learning-sync').evaluate('e=>getComputedStyle(e).position')=='static'
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':1000})
        for theme in ['浅色','深色']:
            page.get_by_role('button',name='切换到'+theme+'模式',exact=True).click()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            if width==390:
                main=page.locator('.is-learning .module-main').bounding_box();side=page.locator('.is-learning .module-aside').bounding_box()
                assert side['y']>=main['y']+main['height']
            page.screenshot(path=str(OUT/f'{width}-{theme}.png'),full_page=True)
    page.get_by_role('button',name='移除当前材料',exact=True).click()
    assert not page.locator('.material-chip').count()
    assert not errors,errors
    print('PASS modes, sample, upload/extraction mock, material text, removal, desktop65/35, mobile stack, themes, sync location')
    b.close()

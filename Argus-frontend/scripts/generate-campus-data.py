"""Generate pinned MOE dictionaries. Tooling only: pip install xlrd pypdf.
Run from any directory. Downloads public source files; no runtime network dependency.
"""
import hashlib
import io
import json
import re
import urllib.request
from pathlib import Path
import xlrd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    'universities': ('https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/202606/W020260618416094865984.xls', '2026-06-17'),
    'majors': ('https://www.moe.gov.cn/srcsite/A08/moe_1034/s3882/202604/W020260427440749576927.pdf', '2026-04'),
}

def main():
    metadata = {}
    raw = {}
    for key, (url, date) in SOURCES.items():
        raw[key] = urllib.request.urlopen(url, timeout=60).read()
        metadata[key] = {'source': url, 'date': date, 'sha256': hashlib.sha256(raw[key]).hexdigest()}
    sheet = xlrd.open_workbook(file_contents=raw['universities']).sheet_by_index(0)
    universities, province = [], ''
    for row in sheet.get_rows():
        cells = [str(c.value).strip() for c in row]
        if not cells[1] and re.match(r'^.+[（(]\d+所', cells[0]):
            province = re.split(r'[（(]', cells[0])[0]
        if cells[5] == '本科':
            assert province, cells
            universities.append({'name': re.sub(r'\s+', '', cells[1]), 'province': province, 'city': cells[4]})
    assert len(universities) == 1412
    assert len({s['name'] for s in universities}) == len(universities)
    assert len({s['province'] for s in universities}) == 31
    assert all(s['name'] and s['province'] for s in universities)
    groups = []
    for page in PdfReader(io.BytesIO(raw['majors'])).pages:
        text = page.extract_text(extraction_mode='layout')
        for line in text.splitlines():
            category = re.search(r'学科门类[：:]\s*(\S+)', line)
            if category:
                groups.append({'label': category[1], 'options': []})
            match = re.match(r'^\s*(\d{6,7}[TK]*)\s+(.+)', line)
            if match:
                name = re.split(r'[（(]', match[2])[0]
                name = re.sub(r'\s+', '', name)
                assert groups and name and not re.search(r'\d|注|学士学位', name), line
                groups[-1]['options'].append(name)
    names = [name for group in groups for name in group['options']]
    assert len(groups) == 13 and len(names) == 883
    assert len(set(names)) == len(names)
    metadata['universities'].update(count=len(universities), provinces=31, scope='全国普通高等学校名单中办学层次为本科的全部院校（含职业本科）；不含港澳台、专科、成人高校及独立科研院所')
    metadata['majors'].update(count=len(names), categories=len(groups))
    for name, data in [('china-universities.json', universities), ('china-majors.json', groups), ('campus-data-sources.json', metadata)]:
        (ROOT / 'src/constants' / name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(metadata, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()

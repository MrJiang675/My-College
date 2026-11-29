"""Offline data assertions; Python standard library only."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(name): return json.loads((ROOT/'src/constants'/name).read_text(encoding='utf-8'))
schools=load('china-universities.json')
assert len(schools)>=1250 and len({s['name'] for s in schools})==len(schools)
assert len({s['province'] for s in schools})==31
assert all(s['name'].strip() and s['province'].strip() for s in schools)
for name in ['南京工程学院','清华大学','深圳大学','兰州理工大学','内蒙古大学']:
    assert any(s['name']==name for s in schools),name
majors=load('china-majors.json')
names=[s for group in majors for s in group['options']]
assert len(names)>=200 and len(set(names))==len(names)
assert set(['哲学','经济学','法学','教育学','文学','历史学','理学','工学','农学','医学','管理学','艺术学']).issubset({g['label'] for g in majors})
for name in ['数学与应用数学','软件工程','电气工程及其自动化','机械设计制造及其自动化','临床医学','汉语言文学','具身智能']:
    assert name in names,name
print(f'PASS {len(schools)} universities / 31 provinces; {len(names)} majors / {len(majors)} categories')

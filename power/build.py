#!/usr/bin/env python3
"""功率半导体五页：power.html 总览 / -pattern / -cycle / -track / -data。
外壳复用 tpl/page_v4.py 的 assemble（与 HBM / CoWoS / PCB / 铜 / HDD 同一套）；正文在 power/content.py，来源表在 power/sources.py。
数字来自 power_data/model_out.json（先跑 model.py）。导航在 tpl/page_v4.py 的 CHAINS 里登记。
本页不写入总账：建议判断只列在 power-track.html。"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tpl')); sys.path.insert(0, os.path.join(ROOT, 'power'))
os.chdir(ROOT)
import page_v4 as T
import article as A
import content as C
from sources import TITLES

T.use('power')
T.SRC_NOTE = 'power/content.py + power/sources.py + power_data/model_out.json'
SECS = C.build(A, TITLES)
M = C.M
tail = '<script>window.POWERM=' + json.dumps(M, ensure_ascii=False, separators=(',', ':')) + '</script><script src="power.js"></script>'
out, STAT, _ = T.assemble(SECS, TITLES, C.H1, title0=C.TITLE0, desc0=C.DESC0, stub='',
                          scripts='<script src="assets/reading.js"></script>', tail=tail, foot='')
for fn, h in out.items():
    open(fn, 'w', encoding='utf-8').write(h)
print('功率半导体 5 页：' + '；'.join(f'{k} 脚注 {v["fn_main"]}、标签 {v["labels"]}、来源 {v["refs"]}' for k, v in STAT.items()))

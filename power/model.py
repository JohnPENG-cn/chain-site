#!/usr/bin/env python3
"""功率半导体市场空间模型与供需平衡（2026-12-16）。
计量单位：需求用销售额（亿美元）——MOSFET、IGBT、SiC、GaN 的颗数和单价差几个数量级，只有金额能相加；
物理单位用 8 英寸等效晶圆投片（万片/月），SiC 另用 6 英寸等效衬底片。
三条独立口径：A 下游自下而上（台数/GW × 单机功率器件价值）；B WSTS 分立器件销售额扣小信号（自上而下）；C 机构口径（Yole xEV、GaN；Grand View 含功率 IC）。
三本账：全球硅基 / 全球 SiC / 全球 GaN 分开算周期；中国账本单列（中国整机产量所需 × 国产化率）。
每个输入标来源键（sources.py）或「估」并写公式。输出 power_data/model_out.json 和 power/power_model.xlsx。"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Y = ['2025', '2026', '2027']

# ---------------- 口径 A：下游自下而上（亿美元） ----------------
DOWN = [
 dict(k='xev', name='新能源车（纯电 + 插混）', unit='百万辆',
      q=[20.0, 21.0, 22.5], v=[330, 330, 330],
      qsrc='2025：IEA 全球电动车销量超过 2000 万辆[iea_exec]；2026：Benchmark 1–10 月 1750 万辆，按月均推全年约 2100 万辆[ev_global]（估）；2027：+7%（估，欧洲与其他地区接替中国增长）',
      vsrc='Yole：xEV 功率器件 2031 年 145 亿美元、2025–2031 年复合 14%[yole_xev]，倒推 2025 年 = 145 / 1.14^6 ≈ 66 亿美元（估）；÷ 2000 万辆 ≈ 330 美元/辆（估）。含主驱逆变器、OBC、DC-DC；单车价值假设不变',
      mix=(0.62, 0.37, 0.01)),
 dict(k='ice', name='燃油车与普通混动', unit='百万辆',
      q=[70.0, 68.0, 67.0], v=[35, 36, 36],
      qsrc='全球轻型车约 9000 万辆减去电动车（估）', vsrc='单车功率器件价值 35 美元（估）', mix=(0.97, 0.02, 0.01)),
 dict(k='pv', name='光伏逆变器', unit='GW',
      q=[655, 556, 570], v=[2.0, 1.9, 1.85],
      qsrc='BNEF：2025 年 655GW、2026 年 556GW[bnef_pv]；2027：+2.5%（估，BNEF 称 2025 年水平要到 2030 年才回来）',
      vsrc='每 W 功率器件 0.002 美元（估）；SiC 降价带动单 W 价值下降', mix=(0.70, 0.29, 0.01)),
 dict(k='ess', name='储能变流器（PCS）', unit='GW',
      q=[90, 115, 135], v=[2.5, 2.4, 2.3],
      qsrc='全球储能新增功率（估，未取得公开装机数，待补）', vsrc='每 W 功率器件 0.0025 美元（估）', mix=(0.70, 0.29, 0.01)),
 dict(k='ind', name='工业（电机驱动、变频器、工业电源、轨交）', unit='指数',
      q=[1.0, 1.04, 1.08], v=[55, 57, 58],
      qsrc='2025 = 1；增速 4% / 4%（估；WSTS 称 2025 年工业类半导体 +5%[wsts_2025]）',
      vsrc='2025 年工业功率器件 55 亿美元（估）', mix=(0.90, 0.09, 0.01)),
 dict(k='grid', name='电网（HVDC、柔性输电、充电桩）', unit='指数',
      q=[1.0, 1.10, 1.12], v=[18, 19, 19.5],
      qsrc='增速 10% / 12%（估）', vsrc='2025 年 18 亿美元（估）', mix=(0.85, 0.15, 0.0)),
 dict(k='dc', name='数据中心与通信电源（含 AI）', unit='指数',
      q=[1.0, 1.55, 2.05], v=[20, 20, 20],
      qsrc='2026 +55%、2027 +32%（估：英飞凌数据中心电源收入 2026 财年约 22 亿欧元、2027 财年预计接近 40 亿欧元[cd_ifx_ai]，约 +80%，行业整体增速低于龙头）',
      vsrc='2025 年 20 亿美元（估）', mix=(0.72, 0.18, 0.10)),
 dict(k='cons', name='消费电子与其他（快充、家电、PC 电源）', unit='指数',
      q=[1.0, 0.99, 1.01], v=[40, 41, 41],
      qsrc='2026 −1%、2027 +2%（估：存储涨价压制手机、PC 出货）', vsrc='2025 年 40 亿美元（估）', mix=(0.90, 0.0, 0.10)),
]
# 分材料：SiC、GaN 用机构锚点，硅基 = 总额 − SiC − GaN
SIC = {'2025': 6.5, '2026': 6.8, '2027': 7.8}      # 估：锚点 Yole 2030 年功率 SiC 器件“接近 100 亿美元”[yole_sic_2512]，按 2025→2030 复合 9% 倒推约 6.5（过剩期增速低于长期）。下游加权法得 41–48 亿（tech_mix），与锚点差 6 倍，原因见局限：xEV 单车 330 美元与 SiC 占比 37% 不能同时成立
GAN = {'2025': 0.6, '2026': 0.8, '2027': 1.1}     # Yole：功率 GaN 2031 年 35 亿美元、复合 35%[yole_gan]，倒推 2025 = 35 / 1.35^6 ≈ 5.8（估）；之后按 35% 增长

def bottom_up():
    rows, tot = [], {y: 0.0 for y in Y}
    share = {t: {y: 0.0 for y in Y} for t in ('si', 'sic', 'gan')}
    for d in DOWN:
        div = 1 if d['unit'] in ('指数',) else 100
        vals = [d['q'][i] * d['v'][i] / div for i in range(3)]
        rows.append(dict(k=d['k'], name=d['name'], unit=d['unit'], q=d['q'], v=d['v'], val=[round(x, 1) for x in vals], qsrc=d['qsrc'], vsrc=d['vsrc'], mix=d['mix']))
        for i, y in enumerate(Y):
            tot[y] += vals[i]
            for j, t in enumerate(('si', 'sic', 'gan')):
                share[t][y] += vals[i] * d['mix'][j]
    tot = {y: round(tot[y], 1) for y in Y}
    tech = {'sic': dict(SIC), 'gan': dict(GAN)}
    tech['si'] = {y: round(tot[y] - SIC[y] - GAN[y], 1) for y in Y}
    # 下游加权的 SiC 金额（用于和锚点对照）
    tech_mix = {t: {y: round(share[t][y], 1) for y in Y} for t in share}
    # 各下游的材料金额（给中国账本用）
    return rows, tot, tech, tech_mix

# ---------------- 口径 B / C ----------------
WSTS_DISC = {'2020': 238.04, '2021': 303.37, '2022': 339.93, '2023': 355.30, '2024': 310.26, '2025': 307.28, '2026': 356.45, '2027': 396.48}  # 亿美元，WSTS 分立器件[jeita_wsts]
SMALL_SIGNAL_SHARE = 0.18   # 估：小信号晶体管、小信号二极管、光耦等非功率分立器件约占分立器件 15–20%，取 18%
GVR_2025 = 601.0            # Grand View：功率半导体 2025 年 601 亿美元，含功率 IC[gvr]

# ---------------- 供给与平衡 ----------------
# 硅基：满产可供销售额。2025 年分立器件全年 −1.0%、处于去库存尾声[jeita_wsts]，假定 2025 年满产可供比需求多 3%（估）。
SI_SURPLUS_2025 = 0.03
SI_CAP_IDX = {'2025': 1.00, '2026': 1.00, '2027': 1.04}   # 8 英寸等效功率产能指数（估：2026 持平——三星关器兴 S7、台积电 2027 年部分 8 英寸停产[bgb_8in]，被中国 12 英寸功率线抵消；2027 +4%）
SI_PRICE = {'2025': 1.00, '2026': 1.07, '2027': 1.11}     # 硅基平均售价指数（估：涨价函 10–20%[bgb_8in]，按约一半传导到全年均价）
SI_UTIL = {'2025': 0.80, '2026': 0.89, '2027': 0.90}      # 8 英寸代工利用率：2025 年 75–80%、2026 年 85–90%（TrendForce 转引[bgb_8in]）

def si_balance(tech):
    d = tech['si']
    full25 = d['2025'] * (1 + SI_SURPLUS_2025)
    out = {}
    for y in Y:
        full = full25 * SI_CAP_IDX[y] * SI_PRICE[y]           # 满产可供（含涨价）
        dem = d[y]
        out[y] = dict(demand=dem, full=round(full, 1), gap=round(full / dem - 1, 3), util=SI_UTIL[y])
    return out

# SiC：衬底（6 英寸等效，万片/年）。中国 2025 年规划产能 390 万片[nami]；全球按中国占六成（估）
SIC_SUB = {'2025': 650.0, '2026': 650.0, '2027': 680.0}
SIC_UP_UTIL = {'2025': 0.50, '2026': 0.55, '2027': 0.60}   # 2025 年上游约 50%（Yole[yole_sic_2512]）
SIC_DEV_UTIL = {'2025': 0.70, '2026': 0.75, '2027': 0.78}  # 2025 年器件线约 70%（Yole[yole_sic_2512]）

def sic_balance():
    return {y: dict(sub_cap=SIC_SUB[y], up_util=SIC_UP_UTIL[y], dev_util=SIC_DEV_UTIL[y],
                    headroom=round(1 / SIC_UP_UTIL[y] - 1, 2)) for y in Y}

# ---------------- 中国账本 ----------------
CN_SHARE_DEMAND = {'xev': 0.62, 'ice': 0.25, 'pv': 0.55, 'ess': 0.55, 'ind': 0.40, 'grid': 0.40, 'dc': 0.25, 'cons': 0.60}  # 估：中国在各下游产量/装机中的份额（xEV 按产量口径：中国 2025 年生产全球近 75% 电动车[iea_exec]，但按销售额份额低于台数份额）
CN_LOCAL = {
  'si':  {'2025': 0.45, '2026': 0.50, '2027': 0.54},   # 估：MOSFET 2026 年 64.5%、汽车 IGBT 2024 年 65–70%（华源证券转引[bgb_8in]），按金额打折，且含高压与进口整机配套
  'sic': {'2025': 0.30, '2026': 0.38, '2027': 0.45},   # 估：2025 年国内 SiC、IGBT 等功率器件国产化率突破 20%（华源证券转引[bgb_8in]）；SiC 单列取 30%
  'gan': {'2025': 0.45, '2026': 0.50, '2027': 0.55},   # 估：英诺赛科 2025 年功率 GaN 全球第一[yole_gan]，但高端数据中心仍以外资为主
}

def china(rows, tech):
    # 中国需求按全球分材料金额 × 中国份额（下游加权）
    out = {}
    cn_tot_share = {}
    for i, y in enumerate(Y):
        g = sum(r['val'][i] for r in rows)
        cn_tot_share[y] = sum(r['val'][i] * CN_SHARE_DEMAND[r['k']] for r in rows) / g
    for y in Y:
        dem = {t: tech[t][y] * cn_tot_share[y] for t in ('si', 'sic', 'gan')}
        # SiC：中国新能源车产量占比高，SiC 份额上调（估 ×1.15）
        dem['sic'] *= 1.6   # 中国新能源车产量占全球近 75%[iea_exec]，SiC 主要由中国纯电 800V 车拉动[yole_xev]
        tot = sum(dem.values())
        dom = sum(dem[t] * CN_LOCAL[t][y] for t in dem)
        out[y] = dict(share=round(cn_tot_share[y], 3), demand=round(tot, 1), domestic=round(dom, 1), imported=round(tot - dom, 1),
                      local_rate=round(dom / tot, 3), by_tech={t: dict(demand=round(dem[t], 1), local=CN_LOCAL[t][y]) for t in dem})
    return out

# ---------------- 要害变量（龙卷风）：结论指标 = 2027 年硅基满产可供 ÷ 需求 − 1 ----------------
TORNADO = [
 dict(k='ai', name='AI 数据中心电源 2027 年规模', lo=0.75, hi=1.25, why='英飞凌 2027 财年指引接近翻倍[cd_ifx_ai]；若云厂 2027 年资本开支放缓，取 −25%'),
 dict(k='p8', name='8 英寸硅基功率产能 2027 年', lo=0.95, hi=1.06, why='三星、台积电退出 vs 中国 12 英寸功率线投产[bgb_8in]'),
 dict(k='price', name='硅基平均售价 2027 年', lo=0.95, hi=1.05, why='涨价函 10–20% 的传导比例不确定[bgb_8in]'),
 dict(k='xev', name='2027 年新能源车销量', lo=0.92, hi=1.06, why='2026 年全球仅 +5%、中国下滑[ev_global]'),
 dict(k='ind', name='2027 年工业需求', lo=0.94, hi=1.06, why='估'),
 dict(k='pv', name='2027 年光伏装机', lo=0.90, hi=1.10, why='BNEF 下修中国装机[bnef_pv]'),
]

def run():
    rows, tot, tech, tech_mix = bottom_up()
    b = {y: round(WSTS_DISC[y] * (1 - SMALL_SIGNAL_SHARE), 1) for y in Y}
    si = si_balance(tech)
    res = dict(years=Y, down=rows, bu_total=tot, by_tech=tech, tech_mix=tech_mix,
               wsts_discrete=WSTS_DISC, td_power=b, small_signal_share=SMALL_SIGNAL_SHARE, gvr_2025=GVR_2025,
               si=si, sic=sic_balance())
    res['dev_bu_vs_td'] = {y: round(tot[y] / b[y] - 1, 3) for y in Y}
    res['cn'] = china(rows, tech)
    base_sup, base_dem = si['2027']['full'], si['2027']['demand']
    seg = {r['k']: r['val'][2] for r in rows}
    si_share = tech['si']['2027'] / tot['2027']
    tor = []
    for t in TORNADO:
        def gap(m):
            s, d = base_sup, base_dem
            if t['k'] == 'ai': d += seg['dc'] * si_share * (m - 1)
            if t['k'] == 'xev': d += seg['xev'] * (m - 1) * 0.62
            if t['k'] == 'pv': d += seg['pv'] * (m - 1) * 0.70
            if t['k'] == 'ind': d += seg['ind'] * (m - 1) * 0.90
            if t['k'] in ('p8', 'price'): s *= m
            return round(s / d - 1, 4)
        tor.append(dict(k=t['k'], name=t['name'], lo=gap(t['lo']), hi=gap(t['hi']), lo_m=t['lo'], hi_m=t['hi'], why=t['why']))
    tor.sort(key=lambda r: -abs(r['hi'] - r['lo']))
    res['tornado'] = tor
    res['tornado_base'] = round(base_sup / base_dem - 1, 4)
    return res

def write_xlsx(r):
    from openpyxl import Workbook
    wb = Workbook(); ws = wb.active; ws.title = '下游自下而上'
    ws.append(['下游', '单位', '量2025', '量2026', '量2027', '单耗2025', '单耗2026', '单耗2027', '金额2025(亿美元)', '金额2026', '金额2027', '量的依据', '单耗依据'])
    for d in r['down']:
        ws.append([d['name'], d['unit'], *d['q'], *d['v'], *d['val'], d['qsrc'], d['vsrc']])
    ws.append(['合计（口径A）', '', '', '', '', '', '', '', *[r['bu_total'][y] for y in Y]])
    w2 = wb.create_sheet('口径对照')
    w2.append(['口径', *Y, '说明'])
    w2.append(['A 下游自下而上', *[r['bu_total'][y] for y in Y], '本模型'])
    w2.append(['B WSTS 分立器件', *[r['wsts_discrete'][y] for y in Y], '含小信号器件'])
    w2.append(['B 扣小信号 18%（估）', *[r['td_power'][y] for y in Y], '功率器件口径'])
    w2.append(['A 相对 B 偏差', *[r['dev_bu_vs_td'][y] for y in Y], ''])
    w2.append(['C Grand View 2025', r['gvr_2025'], '', '', '含功率 IC，不可直接比'])
    w3 = wb.create_sheet('分材料与平衡')
    w3.append(['', *Y])
    for t, n in (('si', '硅基'), ('sic', 'SiC'), ('gan', 'GaN')):
        w3.append([n + ' 需求（亿美元）', *[r['by_tech'][t][y] for y in Y]])
    w3.append(['硅基满产可供（亿美元）', *[r['si'][y]['full'] for y in Y]])
    w3.append(['硅基 可供/需求−1', *[r['si'][y]['gap'] for y in Y]])
    w3.append(['SiC 上游利用率', *[r['sic'][y]['up_util'] for y in Y]])
    w4 = wb.create_sheet('中国账本')
    w4.append(['', *Y])
    for k, n in (('demand', '中国需求'), ('domestic', '国产供给'), ('imported', '进口'), ('local_rate', '国产化率')):
        w4.append([n, *[r['cn'][y][k] for y in Y]])
    w5 = wb.create_sheet('要害变量')
    w5.append(['变量', '低端倍数', '高端倍数', '低端时缺口率', '高端时缺口率', '依据'])
    for t in r['tornado']:
        w5.append([t['name'], t['lo_m'], t['hi_m'], t['lo'], t['hi'], t['why']])
    w6 = wb.create_sheet('WSTS分立历史')
    w6.append(['年', '分立器件（百万美元）'])
    for y, v in r['wsts_discrete'].items(): w6.append([y, v * 100])
    wb.save(os.path.join(ROOT, 'power', 'power_model.xlsx'))

if __name__ == '__main__':
    r = run()
    os.makedirs(os.path.join(ROOT, 'power_data'), exist_ok=True)
    json.dump(r, open(os.path.join(ROOT, 'power_data', 'model_out.json'), 'w'), ensure_ascii=False, indent=1)
    write_xlsx(r)
    print(json.dumps({k: r[k] for k in ('bu_total', 'td_power', 'dev_bu_vs_td', 'by_tech', 'tech_mix', 'si', 'sic', 'cn', 'tornado', 'tornado_base')}, ensure_ascii=False, indent=1))

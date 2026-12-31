# -*- coding: utf-8 -*-
"""航空电源站群 5×20000 篇扩词文章引擎（中文 + 英文通用）
用法（各站 tools/bulk_article.py）:
    import av_article as A
    arts = A.build(DOMAIN, SITE, count=20000, date="2026-12-31")
产出 article: dict(slug, date, cat, img, title, desc, body=[[h2,[p..]],..], kw)
"""
import hashlib, random, datetime

import av_text as T

# ------------------------------------------------------------------ 通用场景库（中文）
ZH_SCENES = [
    ("干线机场机坪", "机坪作业节奏快，过站时间通常只有 40–60 分钟，供电接口要能快速对接。"),
    ("支线机场", "支线机场航班密度低但机型杂，同一台设备往往要兼顾多种电压与插头。"),
    ("通航机场", "通航机场机型以小型固定翼和直升机为主，工位分散、市电条件一般。"),
    ("直升机停机坪", "直升机启动电流大、持续时间短，对电源的短时过载能力要求高。"),
    ("军用机场", "军用机场的保障流程与民用不同，设备要按野外与低温等条件考虑。"),
    ("野战机场", "野外场地没有固定配电，输入多为柴油发电机组，电压与频率波动较大。"),
    ("舰载甲板", "甲板空间狭小、盐雾重、振动大，设备固定与防腐是重点。"),
    ("港口码头", "港口吊装作业多，电缆敷设要避让通道并做好防碾压。"),
    ("飞机总装线", "总装线工位连续作业，供电要稳定，接口与工装配合紧密。"),
    ("维修机库", "维修机库按定检工位排产，同一工位一天可能切换多种机型。"),
    ("喷漆机库", "喷漆机库对防爆与通风有专门要求，地面电源的摆放要避开作业区。"),
    ("定检机库", "定检周期长，设备连续运行时间久，散热与维护便利性更重要。"),
    ("MRO维修厂", "MRO 车间同时承担航线维修与深度检修，设备使用频率高。"),
    ("航电实验室", "航电实验室测试讲究电压稳定与低纹波，常需要可编程输出。"),
    ("试飞基地", "试飞基地的测试科目变化快，供电要能覆盖从起动到满载的全程。"),
    ("试飞站", "试飞站地面保障要求连续供电，并记录每次试验的电压电流数据。"),
    ("无人机试飞场", "无人机试飞场多为外场，供电以小型直流电源和电池充电为主。"),
    ("eVTOL测试场", "eVTOL 测试涉及高压母线，测试电源要覆盖多档电压与保护。"),
    ("航空院校", "航空院校以教学实训为主，设备要便于演示、接口开放、保护完善。"),
    ("维修培训中心", "培训中心反复拆装与接线，插头与电缆的耐用性影响教学节奏。"),
    ("机场货运区", "货运区夜间作业多，照明与设备供电同时运行，负载波动明显。"),
    ("远机位", "远机位没有桥载电源，移动式地面电源与拖车使用频率高。"),
    ("近机位", "近机位以桥载电源为主，改造时要兼顾既有插头与计量方式。"),
    ("高原机场", "高原空气稀薄、散热条件差，设备要按海拔降额计算。"),
    ("寒区机场", "寒区冬季低温，电缆护套变硬、启动电流增大，需要低温预热与保护。"),
    ("海岛机场", "海岛机场盐雾与湿度高，连接器与机箱防腐要求高。"),
    ("航空会展", "会展与临时活动供电时间集中，常采用租赁与快速布场方式。"),
    ("应急保障点", "应急保障点供电条件不确定，设备要能接市电也能接机组。"),
]

EN_SCENES = [
    ("airline ramp", "Ramp turnaround is fast: 40 to 60 minutes per aircraft, so the supply must connect quickly."),
    ("regional airport", "Traffic is light but aircraft types vary, so one unit often has to cover several voltages and plugs."),
    ("general aviation", "Small fixed-wing aircraft and helicopters dominate, stands are scattered and mains power is basic."),
    ("helipad", "Helicopter start current is high for a short time, so short-time overload capability matters."),
    ("military airbase", "Support procedures differ from civil airports and equipment must suit field and cold conditions."),
    ("field airfield", "There is no fixed distribution; diesel generators feed the site with wider voltage and frequency swings."),
    ("naval deck", "Deck space is tight with salt fog and vibration, so fixing and corrosion protection are critical."),
    ("port apron", "Frequent lifting work means cable routes must avoid traffic lanes and be protected from crushing."),
    ("assembly line", "Assembly stations run continuously and interfaces must mate closely with jigs and fixtures."),
    ("MRO hangar", "Heavy check stands handle several aircraft types in one day, so changeover matters."),
    ("paint hangar", "Paint shops have ventilation and hazardous-area rules, so the ground unit sits outside the work zone."),
    ("check hangar", "Long inspection cycles mean long running hours, making cooling and service access important."),
    ("MRO shop", "MRO shops combine line maintenance and deep overhaul, so equipment is used heavily."),
    ("avionics lab", "Avionics testing needs stable, low-ripple output and often programmable settings."),
    ("test base", "Test profiles change quickly and supply must cover everything from start to full load."),
    ("test station", "Flight test support needs continuous supply plus logged voltage and current for each run."),
    ("UAV field", "UAV sites are usually outdoors and rely on small DC supplies and battery charging."),
    ("eVTOL test pad", "eVTOL testing involves high-voltage buses and the supply must cover several voltage classes."),
    ("training school", "Training use means easy demonstration, open interfaces and complete protection."),
    ("training center", "Repeated mating and wiring in training makes connector and cable durability important."),
    ("cargo apron", "Night cargo work runs apron lighting and equipment together, so load swings are visible."),
    ("remote stand", "Remote stands have no bridge power, so mobile units and trailers are used frequently."),
    ("contact stand", "Contact stands use bridge power, and retrofits must respect existing plugs and metering."),
    ("plateau airport", "Thin air on the plateau reduces cooling capacity, so units must be derated for altitude."),
    ("cold airport", "Low winter temperature stiffens cable sheaths and raises start current, so pre-heat and protection matter."),
    ("island airport", "Salt fog and humidity at island airports demand corrosion protection on connectors and enclosures."),
    ("air show", "Event power is concentrated in time and usually rented or mobilised quickly."),
    ("emergency site", "Emergency sites have uncertain power and units must accept either mains or generator input."),
]

# ------------------------------------------------------------------ 通用意图后缀
ZH_INTENTS = {
    "buy": ["价格", "多少钱", "报价", "厂家", "生产厂家", "供应商", "哪家好", "品牌", "定制", "交期", "质保", "售后",
            "采购", "预算", "报价单", "方案报价", "批发价格", "性价比", "来图定制", "选型报价", "成本"],
    "select": ["怎么选", "选型", "如何选型", "选多大", "多大功率", "配多大", "选型指南", "电压怎么选", "功率怎么选",
               "线径怎么选", "配置方案", "配套方案", "选型参数", "规格型号", "选型表", "型号对比", "怎么配",
               "如何计算", "选型要点", "参数对照", "配套方法"],
    "tech": ["原理", "工作原理", "技术参数", "效率", "压降", "线损", "温升", "散热", "电磁兼容", "绝缘", "耐压",
             "保护功能", "并机", "冗余", "控制方式", "通信协议", "特性曲线", "测试方法", "计算公式", "损耗",
             "可靠性", "设计要点", "拓扑结构", "使用寿命", "工作温度"],
    "maint": ["故障", "常见故障", "维修", "维护", "保养", "点检", "巡检要点", "报警处理", "过温", "过流",
              "不启动", "输出电压不稳", "接线", "安装", "调试", "接地", "防雷", "排查", "原因", "使用说明",
              "操作规程", "校准", "维修手册", "散热维护"],
    "app": ["应用", "应用方案", "解决方案", "案例", "作用", "用途", "适用场景", "配置清单", "部署方案",
            "方案设计", "怎么用"],
}
EN_INTENTS = {
    "buy": ["price", "cost", "quote", "for sale", "supplier", "manufacturer", "lead time", "warranty"],
    "select": ["sizing", "selection guide", "how to choose", "power calculation", "configuration", "cable sizing"],
    "tech": ["working principle", "efficiency", "ripple", "voltage drop", "protection", "design guide", "test method"],
    "maint": ["maintenance", "troubleshooting", "fault diagnosis", "inspection", "alarm handling"],
    "app": ["application", "solution", "deployment", "case", "checklist"],
}

QUOTA = {"buy": 0.28, "select": 0.26, "tech": 0.20, "maint": 0.16, "app": 0.10}
CAT_SLUG = {"buy": "buy", "select": "select", "tech": "tech", "maint": "maint", "app": "app"}
CAT_NAME = {"zh": {"buy": "采购与报价", "select": "选型指南", "tech": "技术文章", "maint": "维护与故障", "app": "行业应用"},
            "en": {"buy": "Buying Guide", "select": "Selection Guide", "tech": "Technical", "maint": "Maintenance", "app": "Applications"}}

SUFFIX = {
    "zh": {
        "buy": ["报价构成与配置说明", "影响价格的配置项", "采购前要确认的事项", "询价要提供的参数", "配置清单与交期说明", "价格与配置怎么比"],
        "select": ["按电压、功率、线缆三步确定", "从工况到配置清单", "怎么选：三个参数定档", "选型要点与参数对照", "配置逻辑与算例", "按负载核算功率与压降"],
        "tech": ["原理、参数与计算示例", "从原理到现场参数", "关键参数与常见误区", "计算方法与验证", "工程师视角的拆解", "参数口径与计算过程"],
        "maint": ["原因分析与排查顺序", "现场处理与预防措施", "从告警到定位的检查表", "日常点检与处理要点", "维护周期与检查项", "排查步骤与复位条件"],
        "app": ["场景供电配置与选型要点", "供电方案怎么配", "从电源到接口的配置清单", "部署方式与现场条件", "适用条件与配置参考", "工位布置与容量估算"],
    },
    "en": {
        "buy": ["Price Guide", "Cost Notes", "Quote Checklist", "Buying Notes", "Order Guide"],
        "select": ["Sizing Guide", "Selection Notes", "Power Basics", "Cable Sizing", "Config Notes"],
        "tech": ["Design Notes", "Working Principle", "Test Notes", "Loss Calculation", "Technical Notes"],
        "maint": ["Service Notes", "Fault Guide", "Checklist", "Maintenance Notes", "Field Notes"],
        "app": ["Site Guide", "Deployment Notes", "Application Notes", "Layout Guide", "Case Notes"],
    },
}

PARAS = (2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185, 240, 300)


def _h(s):
    return int(hashlib.md5(s.encode("utf-8")).hexdigest(), 16)


def pick(r, *opts):
    return opts[r.randrange(len(opts))]


# ------------------------------------------------------------------ 站点画像
def profile(domain, SITE):
    """按域名返回锚点表（关键词, 电压 V, 功率 kW, 交流标志, 是否可加场景前缀）。"""
    P = {}
    g = "gpu.nhpwr.com"
    P[g] = dict(prefix="gpu", anchors=[
        ("航空地面电源", 28, 17, 0, 1), ("28V航空直流电源", 28, 17, 0, 1), ("28.5V航空直流电源", 28.5, 17, 0, 1),
        ("270V航空高压直流电源", 270, 30, 0, 1), ("540V航空直流电源", 540, 60, 0, 1), ("航空蓄电池充电机", 28, 9, 0, 1),
        ("航空配电柜", 270, 30, 0, 1), ("无人机地面电源", 28, 3, 0, 0), ("eVTOL地面电源", 540, 60, 0, 0),
        ("航空直流电源", 28, 17, 0, 1), ("飞机地面电源", 28, 17, 0, 1), ("机库地面电源", 28, 28, 0, 1),
        ("航空地面静变电源", 28, 28, 0, 1), ("航空电源监控单元", 28, 17, 0, 0), ("航空工位配电箱", 270, 30, 0, 0),
        ("无人机便携式地面电源", 28, 3, 0, 0), ("28V/300A航空直流地面电源", 28, 8.4, 0, 1),
        ("28.5V/600A航空直流地面电源", 28.5, 17, 0, 1), ("28V/1000A航空直流地面电源", 28, 28, 0, 1),
        ("270V/10kW航空高压直流电源", 270, 10, 0, 0), ("270V/30kW航空高压直流电源", 270, 30, 0, 0),
        ("540V/60kW航空直流电源", 540, 60, 0, 0), ("540V/100kW航空直流电源", 540, 100, 0, 0),
        ("28V/300A智能航空蓄电池充电机", 28, 9, 0, 0), ("28V/100A航空蓄电池充电机", 28, 3, 0, 0),
    ])
    P["400hz.nhpwr.com"] = dict(prefix="freq", anchors=[
        ("115V400Hz航空中频电源", 200, 30, 1, 1), ("400Hz中频静变电源", 200, 72, 1, 1), ("400Hz变频电源", 200, 48, 1, 1),
        ("航空逆变器", 115, 5, 1, 1), ("航空变流器", 220, 30, 1, 1), ("航空TRU整流器", 28, 17, 0, 1),
        ("115V400Hz转28V直流电源", 28, 17, 0, 1), ("400Hz转380V变频电源", 380, 48, 1, 1),
        ("400Hz/30kVA中频静变电源", 200, 24, 1, 1), ("400Hz/90kVA中频静变电源", 200, 72, 1, 1),
        ("400Hz/180kVA中频静变电源", 200, 144, 1, 1), ("400Hz旋转变频机组", 115, 24, 1, 1),
        ("DC28V转AC115V400Hz逆变器", 115, 5, 1, 1), ("DC270V转AC115V400Hz逆变器", 115, 10, 1, 1),
        ("115V400Hz转28V600A TRU整流电源", 28, 17, 0, 1), ("115V400Hz转270V整流电源", 270, 10, 0, 1),
        ("400Hz转50Hz变流电源", 380, 48, 1, 1), ("航空电源假负载", 200, 50, 1, 1), ("航空电源综合测试台", 200, 50, 1, 0),
        ("115V400Hz转AC220V变流器", 220, 10, 1, 0), ("115V400Hz转AC380V变流器", 380, 30, 1, 0),
    ])
    P["junyong.nhpwr.com"] = dict(prefix="mil", anchors=[
        ("24V装甲坦克启动电源", 24, 19.2, 0, 1), ("48V坦克启动电源", 48, 72, 0, 1), ("装甲车启动电源", 24, 19.2, 0, 1),
        ("28V直升机应急启动电源", 28, 22.4, 0, 1), ("直升机地面启动电源", 28, 42, 0, 1), ("军用航空地面电源", 28, 30, 0, 1),
        ("军车启动电源", 24, 14.4, 0, 1), ("舰载直升机启动电源", 28, 30, 0, 1), ("军用28V航空地面电源", 28, 30, 0, 1),
        ("军用400Hz航空中频电源", 200, 30, 1, 1), ("军用270V高压直流电源", 270, 30, 0, 1),
        ("特种车辆48V启动电源", 48, 57.6, 0, 1), ("军队保障车辆启动电源", 24, 14.4, 0, 0),
        ("便携式装甲车启动电源", 24, 14.4, 0, 0), ("便携式直升机启动电源", 28, 11.2, 0, 0),
        ("直升机地面启动电源车", 28, 42, 0, 0), ("舰载28V直升机保障电源", 28, 30, 0, 0),
        ("港口400Hz岸基保障电源", 200, 24, 1, 0), ("军用蓄电池充电机", 24, 9, 0, 0), ("军用蓄电池容量检测仪", 24, 3, 0, 0),
        ("野战便携充电电源", 24, 1.5, 0, 0),
    ])
    P["trailer.nhpwr.com"] = dict(prefix="trl", anchors=[
        ("航空GPU电源拖车", 200, 48, 1, 1), ("航空地面电源车", 200, 160, 1, 1), ("飞机直线加电设备", 200, 30, 1, 1),
        ("桥载电源", 200, 72, 1, 1), ("机库地面电源", 28, 30, 0, 1), ("移动式航空电源", 200, 48, 1, 1),
        ("航空电源车租赁", 200, 72, 1, 1), ("地面电源电缆", 28, 17, 0, 1), ("60kVA航空GPU电源拖车", 200, 48, 1, 1),
        ("90kVA航空GPU电源拖车", 200, 72, 1, 1), ("180kVA航空GPU电源拖车", 200, 144, 1, 1),
        ("200kVA航空地面电源车", 200, 160, 1, 1), ("28V航空地面电源车", 28, 30, 0, 1),
        ("飞机直线加电配电柜", 270, 30, 0, 1), ("直线加电插座箱", 200, 17, 1, 1), ("桥载400Hz电源", 200, 72, 1, 1),
        ("桥载28V直流电源", 28, 20, 0, 1), ("机库固定式28V直流电源", 28, 30, 0, 1), ("机库固定式400Hz电源", 200, 144, 1, 1),
        ("航空电源插头与连接器", 200, 30, 1, 0), ("400Hz地面插座箱", 200, 30, 1, 0), ("航空地面电源车电缆", 28, 17, 0, 0),
    ])
    P["aviationpower.nhpwr.com"] = dict(prefix="avp", anchors=[
        ("aircraft ground power unit", 28, 17, 0, 1), ("28V DC ground power supply", 28, 17, 0, 1),
        ("400Hz static frequency converter", 200, 72, 1, 1), ("270V HVDC ground power", 270, 30, 0, 1),
        ("540V DC power supply", 540, 60, 0, 1), ("transformer rectifier unit", 28, 17, 0, 1),
        ("towable ground power unit", 200, 72, 1, 1), ("helicopter start power unit", 28, 22.4, 0, 1),
        ("aircraft ground power", 28, 17, 0, 1), ("DC ground power unit", 28, 17, 0, 1),
        ("28V/300A DC ground power unit", 28, 8.4, 0, 1), ("28.5V/600A DC ground power unit", 28.5, 17, 0, 1),
        ("28V/1000A DC ground power unit", 28, 28, 0, 1), ("400Hz 30kVA static frequency converter", 200, 24, 1, 1),
        ("400Hz 90kVA static frequency converter", 200, 72, 1, 1), ("270V/30kW HVDC ground power", 270, 30, 0, 0),
        ("540V/60kW HVDC power supply", 540, 60, 0, 0), ("DC 28V to AC 115V 400Hz inverter", 115, 5, 1, 0),
        ("115V 400Hz to 28V TRU rectifier", 28, 17, 0, 0), ("60kVA aviation GPU trailer", 200, 48, 1, 1),
        ("90kVA aviation GPU trailer", 200, 72, 1, 1), ("200kVA aircraft ground power vehicle", 200, 160, 1, 1),
        ("28V helicopter emergency start power", 28, 22.4, 0, 1), ("48V tank start power", 48, 72, 0, 0),
        ("24V armored vehicle start power", 24, 19.2, 0, 0),
    ])
    return P[domain]


def build_pool(prof, SITE):
    """候选关键词池：锚点×意图后缀 + 场景前缀×锚点×后缀（+ 修饰词兜底）。"""
    lang = "en" if SITE.get("lang") == "en" else "zh"
    intents = EN_INTENTS if lang == "en" else ZH_INTENTS
    scenes = [s[0] for s in (EN_SCENES if lang == "en" else ZH_SCENES)]
    pool, seen = [], set()

    def add(kw, cat, anchor, scene, tail):
        if kw in seen:
            return
        seen.add(kw)
        pool.append(dict(kw=kw, cat=cat, anchor=anchor, scene=scene, tail=tail))

    for (kw0, v, p, ac, scened) in prof["anchors"]:
        a = dict(name=kw0, v=v, p=p, ac=bool(ac))
        for cat, tails in intents.items():
            for tail in tails:
                kw = (kw0 + " " + tail) if lang == "en" else (kw0 + tail)
                add(kw, cat, a, None, tail)
    for (kw0, v, p, ac, scened) in prof["anchors"]:
        if not scened:
            continue
        a = dict(name=kw0, v=v, p=p, ac=bool(ac))
        for sc in scenes:
            for cat, tails in intents.items():
                for tail in tails:
                    if lang == "en":
                        kw = "%s %s %s" % (kw0, sc, tail)
                    else:
                        kw = sc + kw0 + tail
                    add(kw, cat, a, sc, tail)
    if len(pool) < 24000:
        mods = (["for", "industrial", "custom", "portable", "heavy duty"] if lang == "en"
                else ["三相", "单相", "便携式", "车载", "移动式", "国产", "定制", "宽温", "大功率", "防盐雾"])
        for (kw0, v, p, ac, scened) in prof["anchors"]:
            a = dict(name=kw0, v=v, p=p, ac=bool(ac))
            for md in mods:
                for cat, tails in intents.items():
                    for tail in tails:
                        if lang == "en":
                            kw = "%s %s %s" % (md, kw0, tail)
                        else:
                            kw = md + kw0 + tail
                        add(kw, cat, a, None, tail)
    return pool


def select(prof, SITE, n_total=20000, seed=None):
    lang = "en" if SITE.get("lang") == "en" else "zh"
    seed = seed or ("av-%s-%s" % (prof["prefix"], lang))
    pool = build_pool(prof, SITE)
    bycat = {}
    for rec in pool:
        bycat.setdefault(rec["cat"], []).append(rec)
    rnd = random.Random(seed)
    cats = list(QUOTA.keys())
    counts = {c: int(n_total * QUOTA[c]) for c in cats}
    counts[cats[0]] += n_total - sum(counts.values())
    chosen = []
    for cat in cats:
        need = counts[cat]
        cands = bycat.get(cat, [])[:]
        rnd.shuffle(cands)
        cnt, picked = {}, []
        n_anchor = len(prof["anchors"])
        cap = max(20, int(need / max(1, n_anchor) * 4.0))
        for mult in (1, 2, 4, 9, 999):
            if len(picked) >= need:
                break
            for rec in cands:
                if len(picked) >= need:
                    break
                nm = rec["anchor"]["name"]
                if cnt.get(nm, 0) >= cap * mult:
                    continue
                if rec in picked:
                    continue
                picked.append(rec)
                cnt[nm] = cnt.get(nm, 0) + 1
        chosen.extend(picked)
    return chosen[:n_total], counts


# ------------------------------------------------------------------ 数值解析
def resolve(rec, lang):
    kw = rec["kw"]
    r = random.Random(_h(kw) ^ 0x9E3779B9)
    a = rec["anchor"]
    scenes = EN_SCENES if lang == "en" else ZH_SCENES
    if rec["scene"]:
        sc = rec["scene"]
    else:
        sc = scenes[r.randrange(len(scenes))][0]
    smap = {s[0]: s[1] for s in scenes}
    stxt = smap.get(sc, "")
    v, p, ac = float(a["v"]), float(a["p"]), a["ac"]
    # 线缆长度分档
    if p <= 10:
        L = r.choice((10, 15, 20, 25, 30, 40, 50))
    elif p <= 40:
        L = r.choice((15, 20, 25, 30, 40, 50, 60, 80))
    else:
        L = r.choice((20, 25, 30, 40, 50, 60, 80, 100, 120))
    # 电流
    if ac:
        # 三相 400Hz：v 为线电压（115V 平台按 200V 线电压计）
        vline = 200.0 if v in (115.0, 200.0) else v
        eff = 0.9
        I = p * 1000.0 / (1.732 * vline * eff)
    else:
        vline = v
        I = p * 1000.0 / v
    # 线径：满足压降 ≤3% 的前三档随机
    valid = []
    for S in PARAS:
        R = 0.0175 * (1.732 if ac else 2.0) * L / S
        if I * R / vline * 100.0 <= 3.0:
            valid.append(S)
    if valid:
        S = valid[min(len(valid) - 1, r.choice((0, 0, 1, 2)))]
    else:
        S = PARAS[-1]
    R = 0.0175 * (1.732 if ac else 2.0) * L / S
    dU = I * R
    drop = dU / vline * 100.0
    Ploss = (3.0 if ac else 1.0) * I * I * (0.0175 * L / S)
    loss = Ploss / (p * 1000.0) * 100.0
    Vend = vline - dU
    It = I * 1.5
    Pac = p * 1000.0 / 0.95
    if ac:
        Iac = Pac / (1.732 * 380 * 0.96)
    else:
        Iac = Pac / (1.732 * 380 * 0.96) if p > 10 else Pac / (220 * 0.96)
    Eyear = Ploss * 8 * 300 / 1000.0
    m = dict(kw=kw, anchor=a["name"], intent=rec["tail"], scene=sc, stxt=stxt,
             v=("%g" % v), p=("%g" % p), L=str(L), S=("%g" % S),
             fI="%.1f" % I, fIt="%.0f" % It, fR="%.3f" % R, fdU="%.1f" % dU, fdrop="%.2f" % drop,
             fPl="%.0f" % Ploss, floss="%.2f" % loss, fVe="%.1f" % Vend, fPac="%.1f" % (Pac / 1000.0),
             fIac="%.1f" % Iac, fEl="%.0f" % Eyear, fEy="%.0f" % (Pac * 8 * 300 / 1000.0),
             fS=("%g" % S), ac=ac)
    return m


def calc_sec(m, lang, r):
    if lang == "en":
        title = T.CALC_EN_TITLE.format(**m)
        p1 = ("Power and current: a %(p)s kW load on the %(v)s V platform draws about %(fI)s A steady state; "
              "short-time overload should be checked at roughly %(fIt)s A (1.5 times), with the breaker set near 1.25 times rated current." % m)
        p2 = ("Cable drop: %(fS)s mm2 copper over %(L)s m gives a loop resistance near %(fR)s ohm, a drop of about %(fdU)s V "
              "(%(fdrop)s percent) and a terminal voltage near %(fVe)s V. Above 3 percent, step up one cable size." % m)
        p3 = ("Loss and annual energy: cable loss is about %(fPl)s W, roughly %(floss)s percent of rated power. At 8 full-load hours "
              "and 300 days a year that is about %(fEl)s kWh; input active power is near %(fPac)s kW at about %(fIac)s A." % m)
        p4 = ("Check: the %(fVe)s V terminal voltage must stay above the load minimum, and a %(p)s kW load should keep more than "
              "20 percent power margin. These figures are estimates; production values follow the signed design confirmation and factory test report." % m)
        return (title, [p1, p2, p3, p4])
    title = T.CALC_ZH_TITLE.format(**m)
    p1 = ("功率与电流：%(v)sV 平台带 %(p)skW 负载，稳态电流 I = P/U ≈ %(fI)sA；按 1.5 倍冲击电流校核短时过载约 %(fIt)sA，"
          "断路器按额定电流的 1.25 倍选取。" % m)
    p2 = ("线缆压降：取铜芯 %(fS)smm²、长度 %(L)sm，回路电阻 R ≈ %(fR)sΩ，压降 ΔU = I×R ≈ %(fdU)sV（占母线 %(fdrop)s%%），"
          "线缆末端电压约 %(fVe)sV；若压降超过 3%%，上调一档截面即可。" % m)
    p3 = ("线损与年耗电：线损 ΔP ≈ %(fPl)sW，约为额定功率的 %(floss)s%%；按每天满载 8 小时、每年 300 天计，全年线损约 %(fEl)skWh，"
          "输入端有功约 %(fPac)skW、输入电流约 %(fIac)sA。" % m)
    p4 = ("校核要点：末端电压 %(fVe)sV 应高于负载允许的下限电压，%(p)skW 负载建议地面电源留两成以上功率余量；"
          "以上为估算示例，量产参数以研发确认书与出厂检验报告为准。" % m)
    return (title, [p1, p2, p3, p4])


# ------------------------------------------------------------------ 成文
def make_article(rec, prof, SITE, idx, date_str):
    lang = "en" if SITE.get("lang") == "en" else "zh"
    m = resolve(rec, lang)
    kw = rec["kw"]
    cat = rec["cat"]
    r = random.Random(_h(kw) ^ 0x51ED2701)
    brand = SITE["brand"]
    blocks = T.EN if lang == "en" else T.ZH
    heads = T.HEAD_EN if lang == "en" else T.HEAD_ZH
    suffixes = SUFFIX[lang][cat]
    max_core = 68 if lang == "en" else (66 - len(brand) - 1)
    cand = [s for s in suffixes if len(kw) + 2 + len(s) <= max_core]
    if cand:
        title = kw + (": " if lang == "en" else "：") + pick(r, *cand)
    elif lang == "en" and len(kw) <= 70:
        title = kw
    elif lang == "zh" and len(kw) + 1 + 4 <= max_core:
        title = kw + "：" + "要点说明"
    else:
        return None
    if len(title) > max_core:
        return None
    intro = pick(r, *(T.INTRO_EN if lang == "en" else T.INTRO_ZH)).format(**m)
    desc = intro
    if len(desc) > 150:
        desc = desc[:148].rstrip("，,；; ") + ("…" if lang == "zh" else "...")
    if len(desc) < 80:
        desc = desc + (" 济南能华航空电源厂家提供选型、报价与按机型定制。" if lang == "zh"
                       else " Nenghua Aviation Power supplies aircraft ground power units from Jinan, China.")
    spec = T.POOLS[cat]
    chosen = list(spec["must"])
    rest = [b for b in spec["pool"] if b not in chosen]
    r.shuffle(rest)
    target = r.randint(4, 5)
    for b in rest:
        if len(chosen) >= target:
            break
        chosen.append(b)
    r.shuffle(chosen)
    sections = []
    for b in chosen:
        tpl = blocks[b][r.randrange(len(blocks[b]))]
        sections.append((heads[b], [tpl.format(**m)]))
    sections.insert(min(len(sections), r.randint(1, 2)), calc_sec(m, lang, r))
    sh = "小结" if lang == "zh" else "Summary"
    sections.append((sh, [pick(r, *(T.SUMMARY_EN if lang == "en" else T.SUMMARY_ZH)).format(**m)]))
    body = [[sections[0][0], [intro] + list(sections[0][1])]] + [[h, ps] for h, ps in sections[1:]]
    slug = "%s-%s-%s" % (prof["prefix"], CAT_SLUG[cat], hashlib.md5(kw.encode("utf-8")).hexdigest()[:10])
    img = SITE["cats"][_h(kw) % len(SITE["cats"])]["img"]
    return dict(slug=slug, date=date_str, cat=CAT_NAME[lang][cat], catkey=CAT_SLUG[cat], img=img,
                title=title, desc=desc, body=body, kw=kw)


def build(domain, SITE, count=20000, date="2026-12-31", seed=None):
    lang = "en" if SITE.get("lang") == "en" else "zh"
    prof = profile(domain, SITE)
    recs, counts = select(prof, SITE, int(count * 1.12), seed)
    start = datetime.date(2025, 7, 1)
    span = (datetime.date(2026, 12, 31) - start).days
    arts, seen_slug, seen_title = [], set(), set()
    skipped = 0
    for i, rec in enumerate(recs):
        off = _h("d" + rec["kw"]) % span
        ds = (start + datetime.timedelta(days=off)).isoformat()
        a = make_article(rec, prof, SITE, i, ds)
        if not a or a["slug"] in seen_slug or a["title"] in seen_title:
            skipped += 1
            continue
        seen_slug.add(a["slug"])
        seen_title.add(a["title"])
        arts.append(a)
        if len(arts) >= count:
            break
    return arts, dict(counts=counts, skipped=skipped, selected=len(recs))

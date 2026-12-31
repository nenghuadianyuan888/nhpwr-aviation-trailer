# -*- coding: utf-8 -*-
"""航空电源站群 5×20000 篇扩词文章：文本块库（中文 / 英文）
每个块提供 3 套等价措辞，配合逐篇数值段与场景句降低 4-gram 相似度。
槽位由 av_article.resolve() 填充：kw anchor scene stxt v p L S I fI fR fdU fdrop fPl floss fVe fS fVend fPac fIac fEy fEl model
禁用词：最 / 第一 / 唯一 / 国家级 / 军工级 / 电话 / 微信 / 手机号 等（QA 会校验）
"""

HEAD_ZH = {
    "sys": "系统构成与供电链路",
    "volt": "电压平台与接口匹配",
    "power": "功率与电流核算方法",
    "cable": "电缆截面与压降控制",
    "conn": "插头、连接器与联锁信号",
    "eff": "效率、纹波与电能质量",
    "protect": "保护逻辑与联锁",
    "env": "环境适应性与防护",
    "std": "标准依据与验收测试",
    "cost": "报价构成与采购要点",
    "custom": "定制能力与厂家核对",
    "scene": "场景工况说明",
    "maint": "点检与维护要点",
    "fault": "常见故障与排查顺序",
    "app": "应用部署与方案要点",
    "buy": "采购流程与供应商核查",
}

ZH = {
    "sys": [
        "从供电链路看，{scene}的{kw}通常由输入配电、功率变换、输出滤波与保护监控四段组成：市电或发电机组进入整流或变频单元，经隔离滤波后送到用电接口，监控单元负责电压、电流与状态信号。",
        "一套完整的{anchor}可以拆成三部分理解：前端输入（市电或机组）、核心变换（整流、变频或变压）与后端输出（电缆、插头与联锁信号）。{kw}的选型问题，多数都能落到这三段之间的参数匹配上。",
        "在{scene}里讨论{kw}，先把链路画出来更省事：电源、电缆与机上接口，每一段都有压降、损耗和载流限制，任何一段超标都会反映到末端电压或保护动作上。",
    ],
    "volt": [
        "{anchor}按 {v}V 平台配置时，先核对机型的额定电压与允许波动范围；直流设备关注母线电压与反接保护，交流设备还要确认相数、频率与相序。",
        "电压平台一旦确定，电缆截面、插头型号与保护阈值就基本跟着确定。{kw}建议先锁定 {v}V 平台，再按 {p}kW 的功率档选具体型号，避免电压对得上而功率不够。",
        "{scene}常见的情况是不同机型共用一个工位：{kw}的做法是把电压档做成可选，输出端配防误插结构与状态识别，减少接错的风险。",
    ],
    "power": [
        "{kw}的功率不宜按额定值刚好选：{p}kW 负载建议按功率因数与启动冲击留出两成以上余量，电流按 I=P/U 估算（{v}V 时约 {fI}A），再据此确定断路器与电缆。",
        "核算{anchor}时先算电流：{v}V 平台带 {p}kW 负载，工作电流约 {fI}A；若负载含电机、泵或启动回路，还要按 1.5 倍左右的冲击电流校核短时过载能力。",
        "现场常见误区是按设备铭牌功率直接报{kw}的规格，忽略线路损耗与冲击电流。按 {p}kW、{v}V 计算，稳态电流约 {fI}A，电缆与保护器件都要按这个数量级往上留余量。",
    ],
    "cable": [
        "按 {L}m 线长、约 {fI}A 电流估算，铜芯 {fS}mm² 的压降约 {fdrop}%，末端电压约 {fVe}V，属于可接受范围；若线长继续增加，建议上调一档截面或改用更高电压平台。",
        "{kw}的线缆选择由电流、长度和允许压降三项决定：本例 {L}m、{fI}A 时选 {fS}mm²，压降约 {fdU}V（{fdrop}%），线损约 {fPl}W，接近 3% 时应加粗一档。",
        "线缆是{scene}里容易被低估的部分：{L}m、{fI}A 条件下 {fS}mm² 铜芯电缆压降约 {fdrop}%，如果现场需要拖地或跨越通道，还要考虑护套耐磨与防碾压。",
    ],
    "conn": [
        "接口部分核对三项：插头型号与机型是否一致、相序或极性是否正确、联锁信号（插好允许供电）是否接通；{kw}出厂前一般按机型配对做通断校验。",
        "{scene}中常见的接口问题是插头型号对但针脚定义不同，导致联锁信号不通、设备无法上电。选{kw}时把机型、插头型号和针脚定义一起提供，能减少现场返工。",
        "连接器的载流量、接触电阻与插拔寿命直接影响末端电压：{fI}A 的工作电流建议选接触电阻低的镀层插针，并定期检查插针氧化与锁紧机构。",
    ],
    "eff": [
        "效率与纹波是{anchor}的两条硬指标：整机效率一般按 90%–96% 区间评估，直流输出的纹波与噪声按毫伏级有效值考核，交流输出还要看波形失真与三相不平衡度。",
        "对{kw}而言，效率每低一个百分点，长期运行的损耗和散热压力都会增加；纹波过大则可能影响机上电子设备，因此验收时应同时记录效率、纹波与温升数据。",
        "电能质量方面，{anchor}要关注输入功率因数、输出波形失真与动态响应：负载突变时电压恢复时间越短，对{scene}的敏感设备越友好。",
    ],
    "protect": [
        "保护项通常包括过压、欠压、过流、短路、过温与缺相（交流）；{kw}还应具备输出联锁与紧急停机接口，保证插头带电插拔前先断电。",
        "{scene}现场建议把保护阈值与负载特性一起设定：{p}kW 负载按 1.2–1.5 倍额定电流设定过流点，过温保护与风道清洁状态联动检查。",
        "联锁是{kw}不应省略的一环：插头到位、接地可靠、门板关闭三个信号同时满足才允许合闸输出，任何一项丢失立即切断输出并给出告警。",
    ],
    "env": [
        "{scene}的环境条件要在选型前说明：环境温度、相对湿度、海拔、盐雾与粉尘都会影响{kw}的降额与防护等级，户外使用建议按 IP54 起步并考虑防雨棚。",
        "温度对{anchor}的影响较直接：高温环境按每升高 10℃ 降额核算，低温环境要确认启动能力与电缆护套的耐寒性；沿海或舰载场景还要提出盐雾防护要求。",
        "如果设备要在{scene}长期运行，{kw}的散热方式（风冷或液冷）、进出风口位置与维护通道都要提前规划，避免热风短路或积尘导致高温保护。",
    ],
    "std": [
        "{kw}的验收建议包含三项记录：出厂检验（耐压、绝缘、保护动作）、满载老化（连续带载不少于 2 小时）与现场调试（末端电压、压降与联锁）。",
        "涉及航空地面保障的{anchor}，通常要参照机场地面设备与航空电源的相关行业规范，把电压波动、纹波、波形失真与接地电阻等指标写进技术协议。",
        "验收时把{scene}的实际负载接上做一次动态测试更能说明问题：记录 {p}kW 满载下的末端电压（约 {fVe}V）、温升与保护动作时间，并与研发确认书逐项核对。",
    ],
    "cost": [
        "{kw}的价格主要由功率档、电压平台、是否配套电缆与插头、监控与联锁配置决定；询价时给出 {v}V/{p}kW 与使用场景，报价才具备可比性。",
        "比较{anchor}报价时，建议把配置清单拆开看：主机、电缆长度（本例 {L}m）、连接器、监控单元与运输包装分别列项，避免低配报价造成的误判。",
        "采购{kw}除了单价，还要确认交期、质保范围、备件供应与调试支持；批量项目可把验收标准与随机资料写进合同附件。",
    ],
    "custom": [
        "非标需求集中在电压档、功率档、插头型号与外形尺寸：{kw}一般按模块化平台派生，{v}V/{p}kW 的配置可在标准平台上调整接口与线缆长度。",
        "选择{anchor}厂家时，建议核对三点：是否有同功率档的成熟平台、能否出具研发确认书与出厂检验报告、是否提供现场调试与选型计算支持。",
        "定制{kw}的沟通清单包括机型、电压、功率、线缆长度（{L}m）、插头型号、使用环境与联锁要求，这些信息齐了，图纸与交期才能一次确认。",
    ],
    "scene": [
        "{stxt}结合{kw}的实际配置，{scene}还要关注 {L}m 电缆的敷设路径与末端电压 {fVe}V 是否满足机上设备要求。",
        "{stxt}因此{kw}在{scene}中要按 {v}V/{p}kW 的工况留出余量，并把电缆（约 {L}m）与接地、联锁一并纳入方案。",
        "{scene}的典型条件是电气接口多、连续运行时间长、转场频繁；{stxt}对{kw}来说，可靠性与维护便利性往往比峰值参数更值得关注。",
    ],
    "maint": [
        "{kw}的日常点检建议按班前、周检、月检三级：班前看电缆与插头外观、接地是否可靠；周检清风道滤网；月检记录满载时的电压、电流与温升。",
        "维护{anchor}时重点是三处：电缆与插头的接触电阻、散热风道与滤网、保护阈值与联锁功能；{L}m 线缆要定期检查护套磨损与压接端子。",
        "长期在{scene}使用的{kw}，建议建立运行台账，记录每次的负载、电压与告警；数据积累后更容易判断是环境问题、线缆老化还是负载变化。",
    ],
    "fault": [
        "{kw}出现告警时可按“先外后内”排查：先查输入电源与相序，再查电缆与插头接触，再看内部保护与散热；{scene}现场跳闸多与线缆压降过大或接头接触不良有关。",
        "输出电压偏低或不稳时，先测空载与带载的末端电压（{L}m 线缆末端约 {fVe}V），再核对电缆截面 {fS}mm² 是否与 {fI}A 电流匹配，随后检查负载是否含冲击电流。",
        "过温保护与过流保护是{anchor}常见的两类停机原因：过温看风道与滤网，过流看负载冲击与阈值设定；复位前务必排除原因，避免反复动作。",
    ],
    "app": [
        "在{scene}部署{kw}时，建议按“工位数量×单工位功率×同时率”估算总容量，再决定单机配置还是并机；{p}kW 的单工位可按 {v}V 平台选型。",
        "{scene}的部署方案要交代清楚三件事：设备摆放与通风、电缆走向与长度（本例 {L}m）、维护通道与备件位置；{kw}的监控接口可接入现场管理系统。",
        "把{kw}纳入{scene}的整体方案时，可与配电柜、监控单元和充电设备统一考虑，减少接口转换；对多工位场景，建议预留扩容的并机接口。",
    ],
    "buy": [
        "询价{kw}时建议提供四类信息：机型与电压（{v}V）、功率（{p}kW）、电缆长度（{L}m）与使用环境，供应商才能给出可比配置与交期。",
        "选择{anchor}供应商可核查：授权与资质、同类项目案例、出厂检验记录与售后响应；把验收指标写入合同，可减少交付分歧。",
        "采购{kw}的常见问题是只比价格不比配置：电缆长度、插头型号、监控功能与联锁配置都会影响报价，建议要求供应商按配置清单报价。",
    ],
}

INTRO_ZH = [
    "围绕“{kw}”，先给结论：{scene}的选型要同时看电压平台（{v}V）、功率档（{p}kW）与线缆长度（{L}m）。下面把依据、核算与现场要点一次说清。",
    "有读者问：{kw}怎么定？结合{scene}的实际工况（{v}V / {p}kW / {L}m），本文按“工况—配置—核算—检查”的顺序展开。",
    "关于{kw}，{scene}项目通常要先明确 {v}V 电压与 {p}kW 功率，再核对 {L}m 电缆的压降。以下为配置口径与核算示例。",
    "“{kw}”——回答这个问题，要从{scene}的现场条件出发：本文以 {v}V、{p}kW、{L}m 电缆为例，给出可落地的配置与校核方法。",
    "{kw}是{scene}项目里被反复问到的问题。直接给结论：先定 {v}V 平台与 {p}kW 功率档，再按 {L}m 线缆核算压降，下面给出完整依据。",
]

SUMMARY_ZH = [
    "小结：回到“{kw}”，{scene}的配置可以按 {v}V/{p}kW、{L}m 电缆、压降 {fdrop}% 这组参数起步；具体参数以项目研发确认书与出厂检验报告为准。",
    "结语：{kw}的关键在于把电压、功率、电缆与环境四项条件对齐；本文示例为 {v}V/{p}kW/{L}m，实际交付以技术协议与研发确认书为准。",
    "要点回顾：{scene}选{kw}，先定 {v}V 电压平台与 {p}kW 功率档，再按 {L}m 线长校核压降（约 {fdrop}%）；交付参数以研发确认书与出厂检验报告为准。",
]

CALC_ZH_TITLE = "本工况配套核算（{v}V / {p}kW / {L}m）"

# ---------------------------------------------------------------- English
HEAD_EN = {
    "sys": "System Architecture and Power Path",
    "volt": "Voltage Platform and Interface Matching",
    "power": "Power and Current Sizing",
    "cable": "Cable Cross-section and Voltage Drop",
    "conn": "Plugs, Connectors and Interlock Signals",
    "eff": "Efficiency, Ripple and Power Quality",
    "protect": "Protection Logic and Interlocks",
    "env": "Environmental Conditions and Ingress Protection",
    "std": "Standards, Acceptance Tests and Records",
    "cost": "Pricing Structure and Purchasing Notes",
    "custom": "Customisation and Supplier Checks",
    "scene": "Site Conditions",
    "maint": "Inspection and Maintenance",
    "fault": "Troubleshooting Sequence",
    "app": "Deployment and System Layout",
    "buy": "Purchasing Process and Supplier Verification",
}

EN = {
    "sys": [
        "Looking at the power path, {kw} for {scene} is made of four parts: input distribution, power conversion, output filtering and monitoring. Mains or a generator feeds the rectifier or converter stage, the output is filtered and isolated, and the monitor tracks voltage, current and status.",
        "A complete {anchor} can be read in three stages: input (mains or generator), conversion (rectification, frequency conversion or transformation) and output (cable, connector and interlock). Most selection questions about {kw} come down to matching parameters between these stages.",
        "When discussing {kw} for {scene}, sketch the chain first: supply, cable and aircraft interface. Every stage has its own voltage drop, loss and current limit, and any weak link shows up as low terminal voltage or a protection trip.",
    ],
    "volt": [
        "For a {v} V platform, confirm the aircraft rated voltage and its tolerance band first. DC equipment also needs reverse-polarity protection, while AC equipment requires the right phase count, frequency and phase sequence.",
        "Once the voltage platform is fixed, cable size, connector type and protection thresholds follow. For {kw}, lock the {v} V platform first and then choose the power class around {p} kW so the voltage matches and the power is sufficient.",
        "A common situation at {scene} is one stand serving several aircraft types. A practical {kw} offers selectable voltage settings plus keyed output connectors and status sensing to reduce mis-connection risk.",
    ],
    "power": [
        "Do not size {kw} exactly at the rated load. For a {p} kW load, leave more than 20 percent margin for power factor and inrush; the current follows I = P/U, about {fI} A at {v} V, which then sets breaker and cable ratings.",
        "Start the sizing of {anchor} with current: {p} kW at {v} V draws about {fI} A. If the load includes motors, pumps or a start circuit, check short-time overload at roughly 1.5 times the running current.",
        "A frequent mistake is ordering {kw} straight from the nameplate power and ignoring line loss and inrush. At {p} kW and {v} V the steady current is about {fI} A, so cables and protective devices need margin above that figure.",
    ],
    "cable": [
        "With {L} m of cable and about {fI} A, a copper conductor of {fS} mm2 gives roughly {fdrop} percent drop and a terminal voltage near {fVe} V, which is acceptable. If the run grows longer, go up one size or move to a higher voltage platform.",
        "Cable choice for {kw} is set by current, length and permitted drop. In this case {L} m at {fI} A calls for {fS} mm2, about {fdU} V of drop ({fdrop} percent) and roughly {fPl} W of loss; above 3 percent, step up one size.",
        "Cable is the underestimated part of {scene}: {L} m at {fI} A on {fS} mm2 copper gives about {fdrop} percent drop. Where the cable lies on the ground or crosses a roadway, add abrasion-resistant sheath and cable protection.",
    ],
    "conn": [
        "Check three items at the interface: the plug type matches the aircraft, polarity or phase sequence is correct, and the interlock signal (plug inserted, supply permitted) is continuous. Units are normally continuity-checked against the aircraft pairing before shipment.",
        "A frequent interface issue at {scene} is a plug that fits but has different pin assignments, so the interlock never closes. Supply aircraft type, plug type and pin definition together when ordering {kw} to avoid rework on site.",
        "Current rating, contact resistance and mating cycles of the connector all affect terminal voltage. At {fI} A, specify plated contacts with low contact resistance and inspect contacts and locking hardware during service.",
    ],
    "eff": [
        "Efficiency and ripple are the two hard figures for {anchor}: overall efficiency is typically assessed between 90 and 96 percent, DC ripple in millivolts RMS, and AC output also by waveform distortion and phase imbalance.",
        "Each percentage point of efficiency lost on {kw} adds long-term losses and heat. Excessive ripple can disturb aircraft electronics, so acceptance should record efficiency, ripple and temperature rise together.",
        "For power quality, {anchor} should be judged on input power factor, output distortion and dynamic response. The shorter the recovery time after a load step, the friendlier the unit is to sensitive equipment at {scene}.",
    ],
    "protect": [
        "Typical protections include over-voltage, under-voltage, over-current, short circuit, over-temperature and phase loss for AC units. {kw} should also provide an output interlock and emergency stop so the plug is never made or broken under load.",
        "Set protection thresholds together with the load profile at {scene}: an over-current trip at 1.2 to 1.5 times rated current for a {p} kW load, with over-temperature protection linked to cooling path condition.",
        "The interlock is not optional on {kw}: plug seated, earth reliable and enclosure closed must all be true before output is enabled, and loss of any signal drops the output with an alarm.",
    ],
    "env": [
        "State the site conditions before selection: ambient temperature, humidity, altitude, salt fog and dust all affect derating and ingress protection of {kw}. Outdoor use should start at IP54 with a rain shelter.",
        "Temperature affects {anchor} directly: derate for high ambient, and for cold climates confirm starting capability and cable sheath cold resistance. Coastal or shipboard sites need a salt-fog protection requirement.",
        "Where equipment runs continuously at {scene}, plan the cooling method (air or liquid), air inlet and outlet positions and service access for {kw} in advance to avoid recirculation or dust build-up.",
    ],
    "std": [
        "Acceptance for {kw} should keep three records: factory test (hipot, insulation, protection operation), full-load burn-in of at least two hours, and site commissioning (terminal voltage, drop and interlock).",
        "For airport ground support, {anchor} normally references the relevant ground support equipment and aircraft power standards; write voltage tolerance, ripple, distortion and earth resistance into the technical agreement.",
        "A dynamic test with the real load at {scene} is more informative: record the terminal voltage near {fVe} V at {p} kW, the temperature rise and the protection trip time, then compare with the signed data sheet.",
    ],
    "cost": [
        "The price of {kw} is driven by power class, voltage platform, whether cable and plug are included, and monitoring or interlock options. Quotes become comparable only when you state {v} V, {p} kW and the application.",
        "When comparing quotes for {anchor}, split the bill of materials: unit, cable length (here {L} m), connector, monitor and packing should be listed separately to avoid comparing a stripped offer against a full one.",
        "Beyond unit price, purchasing {kw} should confirm lead time, warranty scope, spare parts and commissioning support. Bulk projects can attach acceptance criteria and document lists to the contract.",
    ],
    "custom": [
        "Non-standard requests centre on voltage, power class, plug type and envelope. {kw} is usually derived from a modular platform, so a {v} V / {p} kW build can be adapted with different connectors and cable length.",
        "When choosing a supplier for {anchor}, check three things: a proven platform at the same power class, signed design confirmation and factory test reports, and support with selection calculations and commissioning.",
        "The customisation brief for {kw} should list aircraft type, voltage, power, cable length ({L} m), plug type, environment and interlock requirements; with these fixed, drawings and lead time can be confirmed in one pass.",
    ],
    "scene": [
        "{stxt} With {kw} configured this way, {scene} also needs a check on the {L} m cable route and whether the {fVe} V terminal voltage suits the aircraft equipment.",
        "{stxt} That is why {kw} at {scene} should be sized around {v} V and {p} kW with margin, and the cable (about {L} m), earthing and interlock folded into the same plan.",
        "{scene} typically means many electrical interfaces, long running hours and frequent moves. {stxt} For {kw}, reliability and easy maintenance often matter more than headline peak figures.",
    ],
    "maint": [
        "Routine checks on {kw} can follow three levels: before each shift inspect cable and plug condition and earth continuity; weekly clean the cooling path filter; monthly log voltage, current and temperature at full load.",
        "Maintenance of {anchor} focuses on three areas: contact resistance at cable and plug, the cooling path and filter, and protection thresholds and interlocks. The {L} m cable needs periodic checks on sheath wear and crimp terminals.",
        "For {kw} working long hours at {scene}, keep an operating log of load, voltage and alarms. The data makes it easier to tell environment problems from cable ageing or a changed load profile.",
    ],
    "fault": [
        "When {kw} alarms, work from outside in: check input supply and phase sequence, then cable and connector contact, then internal protection and cooling. Trips at {scene} often follow excessive cable drop or a poor joint.",
        "If output is low or unstable, measure terminal voltage no-load and on-load (near {fVe} V at the end of {L} m), then confirm {fS} mm2 suits {fI} A, and finally check the load for inrush current.",
        "Over-temperature and over-current trips are the two common stops on {anchor}: for temperature check airflow and filter, for current check inrush and threshold settings. Clear the cause before resetting to avoid repeated trips.",
    ],
    "app": [
        "To deploy {kw} at {scene}, estimate total capacity from stand count times power per stand times simultaneity factor, then decide between single units and paralleled units. A {p} kW stand fits the {v} V platform.",
        "{scene} layout has to settle three things: unit position and ventilation, cable route and length (here {L} m), and service access and spares. Monitoring on {kw} can tie into the site management system.",
        "When {kw} is part of a wider {scene} scheme, plan it together with distribution cabinets, monitoring and charging equipment to cut interface conversions; multi-stand sites should reserve a paralleling interface for expansion.",
    ],
    "buy": [
        "When requesting a quote for {kw}, provide four items: aircraft type and voltage ({v} V), power ({p} kW), cable length ({L} m) and environment. Only then can suppliers offer comparable configurations and lead times.",
        "Supplier checks for {anchor} cover authorisation and qualifications, similar project references, factory test records and after-sales response. Writing acceptance criteria into the contract reduces disputes at delivery.",
        "The usual purchasing mistake on {kw} is comparing price without comparing scope: cable length, plug type, monitoring and interlock all change the quote, so ask for a line-item bill of materials.",
    ],
}

INTRO_EN = [
    "Short answer on {kw}: for {scene}, size around {v} V, {p} kW and roughly {L} m of cable. This note sets out the reasoning, the loss calculation and the site checks in order.",
    "A reader asked how to specify {kw}. Using a typical {scene} case at {v} V, {p} kW and {L} m, this article runs through conditions, configuration, calculation and inspection.",
    "For {kw}, {scene} projects normally fix the {v} V platform and {p} kW power class first, then check voltage drop over {L} m of cable. The configuration logic and a worked example follow.",
    "How should {kw} be specified? Starting from site conditions at {scene}, this note uses {v} V, {p} kW and {L} m as the worked example and gives the checks that matter in practice.",
    "{kw} comes up repeatedly on {scene} projects. The conclusion first: fix the {v} V platform and {p} kW class, then verify drop over {L} m of cable; the supporting detail follows below.",
]

SUMMARY_EN = [
    "Summary: back to {kw} - a {scene} case can start from {v} V, {p} kW, {L} m of cable and about {fdrop} percent drop. Final values are subject to the signed design confirmation and factory test report.",
    "Conclusion: {kw} works when voltage, power, cable and environment are aligned. This example uses {v} V, {p} kW and {L} m; delivery follows the technical agreement and signed design confirmation.",
    "Key points: for {scene}, choose the {v} V platform and {p} kW class for {kw}, then verify drop over {L} m (about {fdrop} percent). Final parameters are subject to the design confirmation and factory test report.",
]

CALC_EN_TITLE = "Worked Calculation ({v} V, {p} kW, {L} m)"

# 分类 → 模块池（must 必选，pool 可随机补充）
POOLS = {
    "buy": dict(must=["buy"], pool=["cost", "custom", "sys", "volt", "cable", "conn", "std", "protect", "scene", "env"]),
    "select": dict(must=["volt", "power"], pool=["cable", "sys", "conn", "custom", "scene", "cost", "protect", "eff", "env", "app"]),
    "tech": dict(must=[], pool=["sys", "power", "cable", "eff", "protect", "env", "std", "conn", "volt", "fault", "maint", "scene"]),
    "maint": dict(must=["fault", "maint"], pool=["protect", "env", "cable", "conn", "std", "sys", "scene", "power"]),
    "app": dict(must=["app"], pool=["scene", "sys", "cable", "volt", "protect", "env", "eff", "power", "std", "cost"]),
}

CONCL_ZH = {
    "buy": "价格主要由功率档、电压平台、是否配套电缆与插头、监控与联锁配置决定",
    "select": "先按电压平台锁定档位，再按负载功率与线缆长度核算电流和压降",
    "tech": "核心是把输入、变换与输出三段损耗和压降分开算清楚",
    "maint": "先看电缆与接头，再看输入与负载，随后查保护与散热",
    "app": "先明确工位数量、作业时长与转场方式，再定功率档与安装形式",
}

CONCL_EN = {
    "buy": "price is driven by power class, voltage platform, cable and plug scope, and monitoring options",
    "select": "fix the voltage platform first, then check current and drop from load power and cable length",
    "tech": "the key is to keep input, conversion and output losses separate",
    "maint": "check cable and connectors first, then supply and load, then protection and cooling",
    "app": "start from stand count, duty cycle and how the unit moves, then set power class and mounting",
}

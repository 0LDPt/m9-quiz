# -*- coding: utf-8 -*-
"""v3.1 单句听力生成器：尽量多的「互不雷同」单句听力题。

要点：
  - 组件 / 故障 / 现场 / 处置 / 手册 语义配对（液压泵不会报电压低）
  - 每段脚本 = 故障句 + 现场句 + 处置句，句式/现场/处置各 3-5 种轮换
  - 选条目时用 difflib 与已选条目比对：相似度 >= 0.85 的候选直接丢弃（旧版重复是 0.99 级别）
输出 D:\DeepSeek\caucm9\listening_items.json
"""
import io, json, random, re, difflib, collections

OUT = r'D:\DeepSeek\caucm9\listening_items.json'
random.seed(20261108)

# ---------------- 组件（en, zh, 组, 手册）
COMPS = [
    ('hydraulic pump', '液压泵', 'hyd', 'AMM'), ('hydraulic reservoir', '液压油箱', 'hyd', 'AMM'),
    ('hydraulic filter', '液压滤', 'hyd', 'AMM'), ('engine-driven pump', '发动机驱动泵', 'hyd', 'AMM'),
    ('electric hydraulic pump', '电动液压泵', 'hyd', 'AMM'), ('hydraulic accumulator', '液压蓄压器', 'hyd', 'AMM'),
    ('fuel boost pump', '燃油增压泵', 'fuel', 'AMM'), ('fuel filter', '燃油滤', 'fuel', 'AMM'),
    ('fuel nozzle', '燃油喷嘴', 'fuel', 'AMM'), ('fuel quantity indicator', '燃油量指示器', 'fuel', 'AMM'),
    ('fuel shutoff valve', '燃油关断活门', 'fuel', 'AMM'), ('refuel valve', '加油活门', 'fuel', 'AMM'),
    ('engine oil pump', '发动机滑油泵', 'oil', 'AMM'), ('oil filter', '滑油滤', 'oil', 'AMM'),
    ('oil cooler', '滑油冷却器', 'oil', 'AMM'), ('oil pressure sensor', '滑油压力传感器', 'oil', 'AMM'),
    ('integrated drive generator', '整体驱动发电机', 'elec', 'AMM'), ('battery', '电瓶', 'elec', 'AMM'),
    ('bus bar', '汇流条', 'elec', 'AMM'), ('circuit breaker', '断路器', 'elec', 'WDM'),
    ('static inverter', '静变流机', 'elec', 'AMM'), ('transformer rectifier', '变压整流器', 'elec', 'AMM'),
    ('air conditioning pack', '空调组件', 'pneu', 'AMM'), ('cabin pressure controller', '座舱压力控制器', 'pneu', 'AMM'),
    ('outflow valve', '外流活门', 'pneu', 'AMM'), ('bleed valve', '引气活门', 'pneu', 'AMM'),
    ('anti-ice valve', '防冰活门', 'pneu', 'AMM'), ('pressurization sensor', '增压传感器', 'pneu', 'AMM'),
    ('landing gear actuator', '起落架作动筒', 'struct', 'AMM'), ('brake unit', '刹车组件', 'struct', 'AMM'),
    ('nose wheel steering servo', '前轮转弯伺服', 'struct', 'AMM'), ('main landing gear tire', '主起落架轮胎', 'struct', 'AMM'),
    ('shock strut', '减震支柱', 'struct', 'AMM'), ('flap actuator', '襟翼作动筒', 'struct', 'SRM'),
    ('spoiler actuator', '扰流板作动筒', 'struct', 'SRM'), ('elevator control cable', '升降舵操纵钢索', 'struct', 'AMM'),
    ('rudder pedal', '方向舵脚蹬', 'struct', 'AMM'), ('aileron', '副翼', 'struct', 'SRM'),
    ('wing spar', '机翼大梁', 'struct', 'SRM'), ('fuselage skin', '机身蒙皮', 'struct', 'SRM'),
    ('engine fan blade', '发动机风扇叶片', 'eng', 'AMM'), ('compressor blade', '压气机叶片', 'eng', 'AMM'),
    ('turbine blade', '涡轮叶片', 'eng', 'AMM'), ('engine mount', '发动机安装座', 'eng', 'SRM'),
    ('thrust reverser', '反推装置', 'eng', 'AMM'), ('accessory gearbox', '附件齿轮箱', 'eng', 'AMM'),
    ('fire bottle', '灭火瓶', 'safety', 'AMM'), ('smoke detector', '烟雾探测器', 'safety', 'AMM'),
    ('oxygen bottle', '氧气瓶', 'safety', 'AMM'), ('cargo door seal', '货舱门封严', 'struct', 'SRM'),
    ('passenger door', '客舱门', 'struct', 'AMM'), ('avionics fan', '电子设备风扇', 'elec', 'AMM'),
    ('transponder', '应答机', 'elec', 'WDM'), ('cargo restraint net', '货舱固定网', 'struct', 'AMM'),
    ('potable water tank', '饮用水箱', 'struct', 'AMM'), ('windshield wiper', '风挡雨刷', 'elec', 'AMM'),
]

# ---------------- 故障（key, en, zh, 组, 处置 en, 处置 zh）
FAULTS = [
    ('lowp', 'has low pressure', '压力低', 'hyd,fuel,oil,pneu',
     'Service the system and do a pressure check.', '补加并做压力检查。'),
    ('highp', 'has high pressure', '压力高', 'hyd,fuel,oil,pneu',
     'Open the bypass valve and check the relief valve.', '打开旁通活门并检查释压活门。'),
    ('lowlvl', 'has a low fluid level', '液位低', 'hyd,fuel,oil',
     'Fill the reservoir to the correct level and check for leaks.', '加至正确液位并检查渗漏。'),
    ('hitemp', 'is too hot', '温度过高', 'hyd,oil,elec,pneu',
     'Let it cool down and check the cooling path.', '冷却后检查散热路径。'),
    ('leak', 'has an external leak', '外部渗漏', 'hyd,fuel,oil',
     'Find the leak and repair the connection.', '找到渗漏并修理接头。'),
    ('ileak', 'has an internal leak', '内漏', 'hyd,fuel,oil',
     'Do a return flow test and replace the seals.', '做回油流量测试并更换封圈。'),
    ('block', 'is blocked', '堵塞', 'hyd,fuel,oil,pneu',
     'Replace the filter element and do a flow check.', '更换滤芯并做流量检查。'),
    ('cont', 'is contaminated', '污染', 'hyd,fuel,oil',
     'Take a fluid sample and send it to the laboratory.', '取流体样本送实验室。'),
    ('worn', 'is worn beyond limits', '磨损超限', 'struct,eng',
     'Replace the worn part and record the part number.', '更换磨损件并记录件号。'),
    ('crack', 'has a crack', '有裂纹', 'struct,eng',
     'Stop the aircraft and replace the damaged part.', '停场并更换损伤件。'),
    ('loose', 'has loose mountings', '固定松动', 'struct,eng',
     'Torque the mountings to the manual value.', '按手册力矩值重新拧紧。'),
    ('noout', 'has no output', '无输出', 'elec,pneu',
     'Check the power supply and the connector pins.', '检查供电与插头插钉。'),
    ('inter', 'operates intermittently', '工作时断时续', 'elec,pneu,hyd',
     'Do a wiggle test on the harness and the connector.', '对线束与插头做摆动测试。'),
    ('overheat', 'overheats', '过热', 'elec,hyd,eng',
     'Isolate the circuit and check the cooling air.', '隔离该电路并检查冷却空气。'),
    ('calib', 'is out of calibration', '校准失效', 'elec',
     'Remove it and send it to the shop for calibration.', '拆下送车间校准。'),
    ('noise', 'makes an abnormal noise', '有异常噪音', 'hyd,eng,struct',
     'Find the source of the noise before the next flight.', '下次飞行前找出噪音源。'),
    ('vib', 'has excessive vibration', '振动过大', 'eng,hyd,struct',
     'Check the balance and the attachment bolts.', '检查动平衡与固定螺栓。'),
    ('corr', 'shows corrosion', '有腐蚀', 'struct,eng',
     'Clean the area and do a corrosion inspection.', '清洁该区域并做腐蚀检查。'),
    ('short', 'has a short circuit', '短路', 'elec',
     'Isolate the circuit and test the insulation.', '隔离电路并测试绝缘。'),
    ('open', 'has an open circuit', '断路', 'elec',
     'Check continuity across the connector.', '检查插头两端导通性。'),
    ('bind', 'binds during travel', '运动卡滞', 'struct,hyd',
     'Lubricate the linkage and check the travel.', '润滑连杆并检查行程。'),
    ('seized', 'is seized', '卡死', 'struct,eng',
     'Remove it and replace it with a serviceable unit.', '拆下并换上可用件。'),
    ('slow', 'responds too slowly', '响应过慢', 'hyd,pneu,elec',
     'Check the actuator and the control valve.', '检查作动筒与控制活门。'),
    ('lvlsens', 'shows a wrong level indication', '液位指示错误', 'hyd,fuel,oil',
     'Check the sensor wiring and do a calibration test.', '检查传感器线路并做校准测试。'),
    ('dirt', 'is very dirty', '很脏', 'hyd,fuel,oil,pneu',
     'Clean it and replace the filter.', '清洁并更换滤芯。'),
    ('misalign', 'is misaligned', '对不正', 'struct,eng',
     'Loosen the mountings and align it again.', '松开固定并重新对正。'),
    ('deform', 'is deformed', '变形', 'struct,eng',
     'Replace it and do a dimensional check.', '更换并做尺寸检查。'),
    ('insul', 'has damaged insulation', '绝缘损坏', 'elec',
     'Replace the damaged wire and do an insulation test.', '更换损伤导线并做绝缘测试。'),
    ('looseconn', 'has a loose connector', '插头松动', 'elec,pneu',
     'Reconnect it and do a security check.', '重新插好并做牢固检查。'),
    ('stuck', 'is stuck open', '卡在开位', 'pneu,hyd,fuel',
     'Close it manually and replace the unit.', '手动关断并更换该件。'),
]

SIDES = [('left', '左'), ('right', '右'), ('No. 1', '1 号'), ('No. 2', '2 号')]

SCENES = [
    ('The crew reported it after the last flight.', '机组在上一班后报告。'),
    ('The fault was found during the transit check.', '过站检查时发现。'),
    ('It was found during the daily inspection.', '每日检查时发现。'),
    ('The defect was recorded in the technical log.', '缺陷记录在技术记录本上。'),
    ('The problem appeared during the engine run.', '试车时出现问题。'),
    ('It happened during the pressurization test.', '增压测试时发生。'),
    ('The mechanic found it during the walk-around.', '机务绕机检查时发现。'),
    ('It was found after the replacement of the unit.', '更换该部件后被发现。'),
    ('The system failed the operational check.', '系统未通过操作检查。'),
    ('The fault was found during the A check.', 'A 检时发现。'),
    ('The item was rejected in the workshop.', '该件在车间被拒收。'),
    ('The reading was outside the limit in the test.', '测试中读数超出限制。'),
    ('It was found during the overnight check.', '过夜检查时发现。'),
    ('The crew wrote it up on arrival.', '机组落地后填写了报告。'),
]

FAULT_LABEL = {
    'lowp': ('Low pressure', '压力低'), 'highp': ('High pressure', '压力高'),
    'lowlvl': ('Low fluid level', '液位低'), 'hitemp': ('High temperature', '温度高'),
    'leak': ('An external leak', '外部渗漏'), 'ileak': ('An internal leak', '内漏'),
    'block': ('A blockage', '堵塞'), 'cont': ('Contamination', '污染'),
    'worn': ('Worn parts', '磨损'), 'crack': ('A crack', '裂纹'),
    'loose': ('Loose mountings', '固定松动'), 'noout': ('No output', '无输出'),
    'inter': ('Intermittent operation', '工作断续'), 'overheat': ('Overheating', '过热'),
    'calib': ('A calibration error', '校准错误'), 'noise': ('An abnormal noise', '异常噪音'),
    'vib': ('Excessive vibration', '振动过大'), 'corr': ('Corrosion', '腐蚀'),
    'short': ('A short circuit', '短路'), 'open': ('An open circuit', '断路'),
    'bind': ('Binding', '卡滞'), 'seized': ('A seized part', '卡死'),
    'slow': ('A slow response', '响应慢'), 'lvlsens': ('A wrong indication', '指示错误'),
    'dirt': ('Dirt', '脏污'), 'misalign': ('Misalignment', '对不正'),
    'deform': ('Deformation', '变形'), 'insul': ('Damaged insulation', '绝缘损坏'),
    'looseconn': ('A loose connector', '插头松动'), 'stuck': ('A valve stuck open', '活门卡在开位'),
}

TOPIC_OF = {'hyd': 'system', 'fuel': 'system', 'oil': 'system', 'elec': 'system',
            'pneu': 'system', 'eng': 'system', 'struct': 'structure', 'safety': 'safety'}

ALLOWED = {
    'hydraulic pump': ['lowp', 'leak', 'ileak', 'noise', 'vib', 'overheat', 'worn', 'seized', 'slow', 'cont'],
    'hydraulic reservoir': ['lowlvl', 'leak', 'cont', 'dirt', 'lvlsens'],
    'hydraulic filter': ['block', 'cont', 'dirt', 'ileak'],
    'engine-driven pump': ['lowp', 'leak', 'ileak', 'noise', 'vib', 'overheat', 'worn', 'seized'],
    'electric hydraulic pump': ['lowp', 'noout', 'overheat', 'noise', 'inter', 'short'],
    'hydraulic accumulator': ['leak', 'lowp', 'cont', 'noout'],
    'fuel boost pump': ['lowp', 'noout', 'noise', 'leak', 'block', 'dirt'],
    'fuel filter': ['block', 'cont', 'dirt'],
    'fuel nozzle': ['block', 'dirt', 'leak', 'worn', 'cont'],
    'fuel quantity indicator': ['lvlsens', 'calib', 'noout', 'inter'],
    'fuel shutoff valve': ['stuck', 'leak', 'ileak', 'noout', 'bind', 'slow'],
    'refuel valve': ['leak', 'stuck', 'noout', 'block'],
    'engine oil pump': ['lowp', 'leak', 'ileak', 'noise', 'worn', 'seized'],
    'oil filter': ['block', 'cont', 'dirt'],
    'oil cooler': ['leak', 'block', 'cont', 'hitemp'],
    'oil pressure sensor': ['calib', 'lvlsens', 'noout', 'inter'],
    'integrated drive generator': ['noout', 'overheat', 'noise', 'vib', 'inter', 'short', 'worn'],
    'battery': ['noout', 'overheat', 'inter', 'corr', 'lowp'],
    'bus bar': ['noout', 'overheat', 'corr', 'short', 'looseconn'],
    'circuit breaker': ['open', 'short', 'inter', 'looseconn', 'noout'],
    'static inverter': ['noout', 'overheat', 'inter', 'short'],
    'transformer rectifier': ['noout', 'overheat', 'short', 'inter'],
    'air conditioning pack': ['hitemp', 'noout', 'leak', 'block', 'noise', 'overheat'],
    'cabin pressure controller': ['calib', 'noout', 'inter', 'lvlsens'],
    'outflow valve': ['stuck', 'bind', 'slow', 'leak', 'noout'],
    'bleed valve': ['stuck', 'leak', 'noout', 'bind', 'slow'],
    'anti-ice valve': ['stuck', 'leak', 'noout', 'slow'],
    'pressurization sensor': ['calib', 'noout', 'lvlsens', 'inter'],
    'landing gear actuator': ['leak', 'ileak', 'bind', 'seized', 'slow', 'noise', 'worn'],
    'brake unit': ['leak', 'worn', 'overheat', 'vib', 'seized', 'crack'],
    'nose wheel steering servo': ['leak', 'bind', 'slow', 'noout', 'seized'],
    'main landing gear tire': ['worn', 'deform', 'lowp', 'leak', 'vib'],
    'shock strut': ['leak', 'worn', 'misalign', 'crack', 'lowlvl', 'deform'],
    'flap actuator': ['leak', 'bind', 'slow', 'seized', 'noise'],
    'spoiler actuator': ['leak', 'bind', 'slow', 'seized', 'noise'],
    'elevator control cable': ['worn', 'bind', 'noise', 'corr'],
    'rudder pedal': ['bind', 'worn', 'loose', 'misalign'],
    'aileron': ['crack', 'corr', 'deform', 'misalign'],
    'wing spar': ['crack', 'corr', 'deform'],
    'fuselage skin': ['crack', 'corr', 'deform'],
    'engine fan blade': ['worn', 'crack', 'corr', 'deform', 'vib', 'noise'],
    'compressor blade': ['worn', 'crack', 'corr', 'deform'],
    'turbine blade': ['worn', 'crack', 'corr', 'deform', 'overheat'],
    'engine mount': ['crack', 'corr', 'loose', 'worn'],
    'thrust reverser': ['stuck', 'slow', 'leak', 'noout', 'bind'],
    'accessory gearbox': ['leak', 'noise', 'vib', 'worn', 'overheat'],
    'fire bottle': ['leak', 'lowp', 'worn', 'corr'],
    'smoke detector': ['calib', 'noout', 'inter', 'dirt'],
    'oxygen bottle': ['leak', 'lowp', 'corr', 'worn'],
    'cargo door seal': ['leak', 'worn', 'deform', 'crack'],
    'passenger door': ['bind', 'misalign', 'leak', 'worn', 'crack'],
    'avionics fan': ['noise', 'worn', 'seized', 'noout', 'vib'],
    'transponder': ['noout', 'inter', 'calib', 'short', 'open'],
    'cargo restraint net': ['worn', 'crack', 'deform'],
    'potable water tank': ['leak', 'crack', 'cont'],
    'windshield wiper': ['noout', 'seized', 'worn', 'bind'],
}
SIDEABLE = {'hydraulic pump', 'engine-driven pump', 'electric hydraulic pump', 'fuel boost pump',
            'landing gear actuator', 'brake unit', 'flap actuator', 'spoiler actuator',
            'main landing gear tire', 'shock strut', 'bleed valve', 'outflow valve',
            'integrated drive generator', 'engine fan blade', 'fire bottle', 'avionics fan'}

cands = []
for ci, (comp_en, comp_zh, fg, doc) in enumerate(COMPS):
    allowed = ALLOWED.get(comp_en, [])
    for fi2, fault in enumerate(FAULTS):
        key, fen, fzh, groups, aen, azh = fault
        if key not in allowed:
            continue
        if comp_en in SIDEABLE:
            side_en, side_zh = SIDES[(ci + fi2) % 4]
            fakt = ['The %s %s.' % (comp_en, fen),
                    'The %s on the %s side %s.' % (comp_en, side_en, fen),
                    'The %s %s, and the crew found it late.' % (comp_en, fen)]
            faktz = ['%s%s。' % (comp_zh, fzh),
                     '%s侧%s%s。' % (side_zh, comp_zh, fzh),
                     '%s%s，机组发现得较晚。' % (comp_zh, fzh)]
        else:
            fakt = ['The %s %s.' % (comp_en, fen),
                    'The crew found that the %s %s.' % (comp_en, fen),
                    'The %s %s, and the crew found it late.' % (comp_en, fen)]
            faktz = ['%s%s。' % (comp_zh, fzh),
                     '机组发现%s%s。' % (comp_zh, fzh),
                     '%s%s，机组发现得较晚。' % (comp_zh, fzh)]
        k = (ci * 3 + fi2) % 3
        fact, factz = fakt[k], faktz[k]
        scene_en, scene_zh = SCENES[(ci * 5 + fi2 * 3) % len(SCENES)]
        act_variants = [
            aen,
            '%s Then do a leak check.' % aen,
            '%s Refer to the %s for the procedure.' % (aen, doc),
            '%s Record the result in the technical log.' % aen,
        ]
        actz_variants = [
            azh,
            azh[:-1] + '，然后做渗漏检查。',
            azh[:-1] + '，程序见 %s。' % doc,
            azh[:-1] + '，并把结果记入技术记录本。',
        ]
        ai = (ci + fi2 * 2) % 4
        script = ' '.join([fact, scene_en, act_variants[ai]])
        script_zh = factz + scene_zh + actz_variants[ai]
        fl_en, fl_zh = FAULT_LABEL[key]
        others = [x for x in FAULT_LABEL if x != key]
        random.shuffle(others)
        qt = 'problem' if (ci + len(key)) % 2 == 0 else 'action'
        if qt == 'problem':
            q, zhq = 'What is the problem?', '问题是什么？'
            opts = [fl_en, FAULT_LABEL[others[0]][0], FAULT_LABEL[others[1]][0]]
        else:
            q, zhq = 'What should the mechanic do?', '机务应该怎么做？'
            otra = [f for f in FAULTS if f[0] != key]
            random.shuffle(otra)
            opts = [aen, otra[0][4], otra[1][4]]
        shift = (ci + fi2) % 3
        if shift:
            opts = opts[shift:] + opts[:shift]
        cands.append({'topic': TOPIC_OF[fg], 'script': script, 'q': q, 'opts': opts,
                      'zh': script_zh, 'zhq': zhq, 'ans': opts.index([fl_en if qt == 'problem' else aen][0])})

# ---------------- 手册问答（由故障引出，topic: document）
DOC_KINDS = [
    ('part number', '件号'), ('torque value', '力矩值'), ('removal procedure', '拆卸程序'),
    ('inspection interval', '检查间隔'), ('wiring diagram', '线路图'), ('rigging procedure', '校装程序'),
]
DOC_ANS = {'part number': 'The IPC.', 'torque value': 'The AMM.', 'removal procedure': 'The AMM.',
           'inspection interval': 'The MPD.', 'wiring diagram': 'The WDM.', 'rigging procedure': 'The AMM.'}
DOC_OPTS = {'part number': ['The IPC.', 'The AMM.', 'The WDM.'],
            'torque value': ['The AMM.', 'The IPC.', 'The SRM.'],
            'removal procedure': ['The AMM.', 'The IPC.', 'The WDM.'],
            'inspection interval': ['The MPD.', 'The AMM.', 'The IPC.'],
            'wiring diagram': ['The WDM.', 'The AMM.', 'The IPC.'],
            'rigging procedure': ['The AMM.', 'The SRM.', 'The IPC.']}
for ci, (comp_en, comp_zh, fg, doc) in enumerate(COMPS):
    for fi2, fault in enumerate(FAULTS):
        key, fen, fzh, groups, aen, azh = fault
        if key not in ALLOWED.get(comp_en, []):
            continue
        kind_en, kind_zh = DOC_KINDS[(ci + fi2) % len(DOC_KINDS)]
        script = 'The %s %s. Where do you find the %s?' % (comp_en, fen, kind_en)
        script_zh = '%s%s，%s在哪里查？' % (comp_zh, fzh, kind_zh)
        q, zhq = 'Which document do you use?', '用哪本手册？'
        opts = list(DOC_OPTS[kind_en])
        cands.append({'topic': 'document', 'script': script, 'q': q, 'opts': opts,
                      'zh': script_zh, 'zhq': zhq, 'ans': opts.index(DOC_ANS[kind_en])})

# ---------------- 检查/程序类（topic: procedure）
CHECKS = [
    ('wheel and tire', '机轮轮胎', 'every transit', '每个过站'),
    ('brake wear indicator', '刹车磨损指示', 'every 50 flight hours', '每 50 飞行小时'),
    ('engine oil level', '发动机滑油液位', 'every 24 hours', '每 24 小时'),
    ('hydraulic fluid level', '液压油液位', 'every daily check', '每个日检'),
    ('cabin pressure schedule', '座舱压力计划', 'every 100 flight hours', '每 100 飞行小时'),
    ('fire bottle pressure', '灭火瓶压力', 'every monthly check', '每月检查'),
    ('oxygen pressure', '氧气压力', 'every preflight', '每个航前'),
    ('shock strut extension', '减震支柱伸出量', 'every weekly check', '每周检查'),
    ('cargo net condition', '货舱网状态', 'every transit', '每个过站'),
    ('landing light', '着陆灯', 'every preflight', '每个航前'),
]
for ck in CHECKS:
    en, zh, when_en, when_zh = ck
    script = 'Check the %s %s.' % (en, when_en)
    script_zh = '%s%s检查%s。' % (when_zh, en, zh) if False else '%s检查%s。' % (when_zh, zh)
    q, zhq = 'When do you do this check?', '这个检查什么时候做？'
    others = [x[2] for x in CHECKS if x[2] != when_en]
    opts = [when_en.capitalize() + '.', others[0].capitalize() + '.', others[1].capitalize() + '.']
    cands.append({'topic': 'procedure', 'script': script, 'q': q, 'opts': opts,
                  'zh': script_zh, 'zhq': zhq, 'ans': 0})

MORE_PAIRS = [
    ('install the new seal', 'clean the mating surface', '装新封圈', '先清洁配合面'),
    ('close the cowling', 'check the wiring routing', '关整流罩', '先检查线束走向'),
    ('pressurize the hydraulic system', 'fill the reservoir', '给液压系统增压', '先加满油箱'),
    ('operate the gear', 'remove the ground lock', '收放起落架', '先取地面锁'),
    ('test the Mach warning', 'check the pitot heat', '测试马赫警告', '先检查皮托管加热'),
    ('do the engine wash', 'cover the electrical connectors', '洗发动机', '先保护插头'),
    ('charge the accumulator', 'check the nitrogen pressure', '给蓄压器充气', '先检查氮气压力'),
    ('rotate the tire', 'mark the tread', '倒胎', '先标记胎面'),
    ('install the access panel', 'check the seal groove', '装盖板', '先检查密封槽'),
    ('sign the job card', 'do the final inspection', '签署工卡', '先做最终检查'),
    ('dispatch the aircraft', 'clear all the open defects', '放行飞机', '先关闭所有未决缺陷'),
    ('refuel the aircraft', 'bond the fuel truck', '给飞机加油', '先给油车接地'),
]
for pi, (second_en, first_en, second_zh, first_zh) in enumerate(MORE_PAIRS):
    script = 'Before you %s, %s.' % (second_en, first_en)
    script_zh = '%s之前，%s。' % (second_zh, first_zh)
    q, zhq = 'What do you do first?', '先做什么？'
    opts = [first_en.capitalize() + '.', second_en.capitalize() + '.', 'Do both at the same time.']
    cands.append({'topic': 'procedure', 'script': script, 'q': q, 'opts': opts,
                  'zh': script_zh, 'zhq': zhq, 'ans': 0})

# ---------------- 限值扩展（topic: procedure）
EXTRA_LIMITS = [
    ('engine exhaust', '发动机排气', 'temperature', '温度', 'degrees C', 650),
    ('hydraulic pump outlet', '液压泵出口', 'pressure', '压力', 'psi', 3100),
    ('cabin door seal', '客舱门封严', 'gap', '间隙', 'mm', 2),
    ('turbine blade', '涡轮叶片', 'clearance', '间隙', 'mm', 4),
    ('engine oil', '发动机滑油', 'consumption', '消耗', 'liters per hour', 0.5),
    ('tire', '轮胎', 'groove depth', '沟槽深度', 'mm', 2.5),
    ('brake', '刹车', 'wear pin length', '磨损销长度', 'mm', 1.2),
    ('windshield', '风挡', 'heating resistance', '加热电阻', 'ohms', 12),
]
for li3, (sys_en, sys_zh, par_en, par_zh, unit, limit) in enumerate(EXTRA_LIMITS):
    for r in range(2):
        reading = round(limit * (0.6 if r == 0 else 1.25), 2)
        script = ('The %s %s is %s %s. The limit is %s %s. Write a defect in the log.'
                  % (sys_en, par_en, reading, unit, limit, unit))
        script_zh = '%s%s为 %s %s，限制值 %s %s。在记录本上填写缺陷。' % (
            sys_zh, par_zh, reading, unit, limit, unit)
        q, zhq = 'What is wrong with the reading?', '这个读数有什么问题？'
        opts = ['It is below the limit.', 'It is above the limit.', 'It is within the limit.']
        cands.append({'topic': 'procedure', 'script': script, 'q': q, 'opts': opts,
                      'zh': script_zh, 'zhq': zhq, 'ans': 0 if r == 0 else 1})


# ---------------- 追加：程序/安全/工具（补足主题配额）
MORE_CHECK = [
    ('emergency exit light', '应急出口灯', 'every preflight', '每个航前'),
    ('cargo fire detector', '货舱火警探测器', 'every monthly check', '每月检查'),
    ('apu oil level', 'APU 滑油液位', 'every daily check', '每个日检'),
    ('engine inlet', '发动机进气道', 'every walk-around', '每次绕机'),
    ('static port', '静压孔', 'every preflight', '每个航前'),
    ('propeller spinner', '螺旋桨整流罩', 'every transit', '每个过站'),
    ('cabin door warning light', '客舱门警告灯', 'every preflight', '每个航前'),
    ('crew oxygen mask', '机组氧气面罩', 'every 100 hours', '每 100 小时'),
    ('wheel brake temperature', '机轮刹车温度', 'every transit', '每个过站'),
    ('fuel sump drain', '燃油沉淀槽', 'every daily check', '每个日检'),
]
for en, zh, when_en, when_zh in MORE_CHECK:
    script = 'Check the %s %s.' % (en, when_en)
    script_zh = '%s检查%s。' % (when_zh, zh)
    q, zhq = 'When do you do this check?', '这个检查什么时候做？'
    opts = [when_en.capitalize() + '.', 'Every 500 flight hours.', 'Every 12 months.']
    cands.append({'topic': 'procedure', 'script': script, 'q': q, 'opts': opts,
                  'zh': script_zh, 'zhq': zhq, 'ans': 0})

MORE_SAFE = [
    ('Do not open the APU cowling until the APU has stopped.', 'APU 停车前不要打开 APU 整流罩。', 'What must you wait for?', ['The APU to stop.', 'The fuel to drain.', 'The battery to charge.'], 0),
    ('Wear ear protection near the running engine.', '发动机运转时戴护耳。', 'What must you wear?', ['Ear protection.', 'Gloves.', 'A harness.'], 0),
    ('Use a ladder with a safety rail to reach the wing.', '上翼要用带护栏的梯子。', 'What kind of ladder?', ['One with a safety rail.', 'Any short ladder.', 'A step stool.'], 0),
    ('Do not use compressed air to clean your hands.', '不要用压缩空气吹手。', 'What must you not use?', ['Compressed air.', 'A brush.', 'A cloth.'], 0),
    ('Keep the work area clean and free of oil.', '工作区保持清洁无油。', 'How must the work area be?', ['Clean and free of oil.', 'Warm and dry only.', 'Locked and empty.'], 0),
    ('Do not touch the hot engine parts after shutdown.', '停车后不要触摸发动机热部件。', 'What must you not touch?', ['Hot engine parts.', 'The battery.', 'The tire.'], 0),
    ('Bond the aircraft before you connect the fuel hose.', '接油管前给飞机接地。', 'What do you do before the hose?', ['Bond the aircraft.', 'Start the pump.', 'Open the valve.'], 0),
    ('Do not leave tools inside the engine inlet.', '不要把工具留在进气道里。', 'Where must tools not be left?', ['Inside the engine inlet.', 'In the tool box.', 'On the ground.'], 0),
    ('Use a respirator when you spray the paint.', '喷漆时戴呼吸器。', 'What must you use?', ['A respirator.', 'A cap.', 'Safety shoes.'], 0),
    ('Do not operate the cargo door in strong wind.', '大风时不要操作货舱门。', 'When must you not operate the door?', ['In strong wind.', 'At night.', 'When cold.'], 0),
    ('Put the wheel chocks in place before you release the brakes.', '松刹车前放轮挡。', 'What do you put in place?', ['The wheel chocks.', 'The tow bar.', 'The jacks.'], 0),
    ('Do not mix different types of hydraulic fluid.', '不要混用不同型号液压油。', 'What must you not do?', ['Mix fluid types.', 'Check the level.', 'Clean the filter.'], 0),
    ('Use a face shield when you use the grinder.', '用角磨机时戴面罩。', 'What must you wear?', ['A face shield.', 'Cotton gloves.', 'A cap.'], 0),
    ('Do not walk under a jacked aircraft without locks.', '没有安全锁不要走到顶升的飞机下面。', 'What must you do first?', ['Install the locks.', 'Lower the aircraft.', 'Start the APU.'], 0),
    ('Keep a fire watch during the fuel tank repair.', '油箱修理时要看火。', 'What must you keep?', ['A fire watch.', 'A tester.', 'A camera.'], 0),
    ('Do not use the mobile phone near the fuel vent.', '燃油通气口附近不要用手机。', 'What must you not use?', ['A mobile phone.', 'A torch.', 'Gloves.'], 0),
    ('Wear a safety harness on the wing.', '在机翼上要系安全带。', 'What must you wear?', ['A safety harness.', 'A rain coat.', 'Sunglasses.'], 0),
    ('Do not start the engine with the cowling open.', '整流罩打开时不要起动发动机。', 'When must you not start?', ['With the cowling open.', 'With the fuel low.', 'At night.'], 0),
    ('Do not use a damaged sling.', '不要使用损坏的吊带。', 'What is not allowed?', ['A damaged sling.', 'A new sling.', 'A rated sling.'], 0),
    ('Check the fire extinguisher date before use.', '使用前检查灭火瓶有效期。', 'What do you check first?', ['The date.', 'The weight.', 'The hose.'], 0),
]
QZ = {
    'What must you wait for?': '要等什么？', 'What must you wear?': '必须穿戴什么？',
    'What kind of ladder?': '用什么样的梯子？', 'What must you not use?': '不能使用什么？',
    'How must the work area be?': '工作区应该怎样？', 'What must you not touch?': '不能触摸什么？',
    'What do you do before the hose?': '接油管前做什么？', 'Where must tools not be left?': '工具不能留在哪里？',
    'When must you not operate the door?': '什么时候不能操作舱门？', 'What do you put in place?': '要放好什么？',
    'What must you not do?': '不能做什么？', 'What do you do first?': '先做什么？',
    'What must you keep?': '要保持什么？', 'When must you not start?': '什么时候不能起动？',
    'What is not allowed?': '不允许什么？', 'What do you check first?': '先检查什么？',
    'What must you use?': '必须使用什么？', 'What is required?': '需要什么？',
    'What is not permitted?': '不允许什么？', 'What do you connect first?': '先接什么？',
    'How many persons?': '需要几个人？', 'What must be installed?': '必须装什么？',
    'What must be near the work area?': '工作区附近要放什么？', 'What do you need?': '需要什么？',
}
for s_en, s_zh, q, opts, ans in MORE_SAFE:
    cands.append({'topic': 'safety', 'script': s_en, 'q': q, 'opts': opts, 'zh': s_zh,
                  'zhq': QZ.get(q, '这道题问什么？'), 'ans': ans})

MORE_TOOLS = [
    ('a torque wrench', '力矩扳手', 'tighten the bolts', '拧紧螺栓'),
    ('a multimeter', '万用表', 'check the resistance', '测量电阻'),
    ('a borescope', '内窥镜', 'look into the combustion chamber', '观察燃烧室'),
    ('a pressure regulator', '调压器', 'set the test pressure', '设定测试压力'),
    ('a vacuum cleaner', '吸尘器', 'clean the avionics racks', '清洁电子设备架'),
    ('a safety walk boot', '钢头工作鞋', 'protect the feet', '保护脚'),
    ('a hacksaw', '钢锯', 'cut the tube', '切割管子'),
    ('a tube bender', '弯管器', 'bend the rigid line', '弯硬管'),
    ('a heat gun', '热风枪', 'shrink the sleeving', '缩紧套管'),
    ('a leak detector', '检漏仪', 'find the gas leak', '找气体渗漏'),
    ('a crimping tool', '压接钳', 'crimp the contacts', '压接插钉'),
    ('a safety wire pliers', '保险丝钳', 'twist the lock wire', '绞保险丝'),
    ('a torque multiplier', '力矩倍增器', 'apply a high torque', '施加大力矩'),
    ('a measuring tape', '卷尺', 'measure the length', '测量长度'),
]
for t_en, t_zh, act_en, act_zh in MORE_TOOLS:
    script = 'The mechanic uses %s to %s.' % (t_en, act_en)
    script_zh = '机务用%s%s。' % (t_zh, act_zh)
    q, zhq = 'Which tool is this?', '这是什么工具？'
    others = [t for t in MORE_TOOLS if t[0] != t_en]
    opts = [t_en.capitalize(), others[0][0].capitalize(), others[1][0].capitalize()]
    cands.append({'topic': 'tool', 'script': script, 'q': q, 'opts': opts,
                  'zh': script_zh, 'zhq': zhq, 'ans': 0})

# ---------------- 打乱选项顺序（正确答案位置随机）
for c in cands:
    correct = c['opts'][c['ans']]
    opts = list(c['opts'])
    random.shuffle(opts)
    c['opts'] = opts
    c['ans'] = opts.index(correct)

# ---------------- 选取（相似度阈值 0.85，按主题配额）
def norm(s):
    s = s.lower()
    s = re.sub(r'[^a-z0-9 ]+', ' ', s)
    return ' '.join(s.split())

def toks(s):
    return set(norm(s).split())

QUOTA = {'system': 150, 'structure': 95, 'procedure': 135, 'document': 140, 'safety': 45, 'tool': 36}
buckets = collections.defaultdict(list)
for c in cands:
    buckets[c['topic']].append(c)
for k in buckets:
    random.shuffle(buckets[k])

picked, pn, pt = [], [], []

def norm(s):
    s = s.lower()
    s = re.sub(r'[^a-z0-9 ]+', ' ', s)
    return ' '.join(s.split())

def toks(s):
    return set(norm(s).split())

def try_add(c):
    n = norm(c['script'])
    t = toks(c['script'])
    for k, o in enumerate(pn):
        if abs(len(n) - len(o)) > 0.5 * max(len(n), len(o)):
            continue
        if len(t & pt[k]) / max(1, len(t | pt[k])) < 0.4:
            continue
        if difflib.SequenceMatcher(None, n, o, autojunk=False).ratio() >= 0.85:
            return False
    picked.append(c)
    pn.append(n)
    pt.append(t)
    return True

for topic, quota in QUOTA.items():
    cnt = 0
    for c in buckets.get(topic, []):
        if cnt >= quota:
            break
        if try_add(c):
            cnt += 1

# 二次严格去重：去掉所有与更早条目相似度 >= 0.85 的条目（不用任何预筛）
final, fn = [], []
for c, n in zip(picked, pn):
    ok = True
    for o in fn:
        if difflib.SequenceMatcher(None, n, o, autojunk=False).ratio() >= 0.85:
            ok = False
            break
    if ok:
        final.append(c)
        fn.append(n)
picked, pn = final, fn
print('after strict pass:', len(picked))

print('candidates', len(cands), 'picked', len(picked))
print('topics', collections.Counter(c['topic'] for c in picked))
for i, c in enumerate(picked, 1):
    c['id'] = i
    c['audio'] = 'audio/L%03d.mp3' % i
json.dump(picked, io.open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

mx = 0.0
worst = None
for i in range(len(pn)):
    for j in range(i + 1, len(pn)):
        a, b = pn[i], pn[j]
        if abs(len(a) - len(b)) > 0.5 * max(len(a), len(b)):
            continue
        r = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
        if r > mx:
            mx, worst = r, (picked[i]['id'], picked[j]['id'])
print('max pairwise similarity', round(mx, 3), 'at', worst)

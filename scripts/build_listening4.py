# -*- coding: utf-8 -*-
"""生成「情景对话」听力题（一段录音含多个题目）。v2.7 扩充版。
   输出 D:\DeepSeek\caucm9\listening_dialogues.json
   结构: {id, topic, kind:'dialog', scene, lines:[{sp,t}], script, zh,
          qs:[{q, opts:[A,B,C], ans, zhq}], audio:'audio/Dxxx.mp3'}
   前 12 个场景模板保持原顺序（D001-D043 音频不变），后面追加 28 个新场景模板。
"""
import io, json, os
from collections import Counter

BASE = r"D:\DeepSeek\caucm9"


def D(scene, topic, lines, qs):
    """lines: [(sp, en, zh)]; qs: [(q, opts, ans, zhq)]"""
    return {"scene": scene, "topic": topic, "lines": lines, "qs": qs}


def U(s):
    """句首大写（只改第一个字符，不动专有名词）。"""
    return s[:1].upper() + s[1:] if s else s


def build():
    items = []

    # ================= 原有 12 类（顺序不可变，对应 D001-D043） =================
    # ---------- 1. 轮胎割伤 ----------
    tires = [
        ("left main landing gear tire", "左主起落架轮胎"),
        ("right main landing gear tire", "右主起落架轮胎"),
        ("nose landing gear tire", "前起落架轮胎"),
        ("left main wheel", "左主轮"),
        ("right main wheel", "右主轮"),
    ]
    for en, zh in tires:
        items.append(D(
            scene="绕机检查 · 轮胎割伤",
            topic="procedure",
            lines=[
                ("A", "I found a cut on the %s." % en, "我在%s上发现一个割伤。" % zh),
                ("B", "Is the cut deep?", "割伤深吗？"),
                ("A", "Yes. The cut is two millimeters deep.", "是的，割伤深两毫米。"),
                ("B", "Remove the wheel and install a new tire.", "拆下机轮，装一个新轮胎。"),
                ("A", "Do I need the torque value?", "我需要力矩值吗？"),
                ("B", "Yes. It is in the AMM.", "需要，在 AMM 里。"),
            ],
            qs=[
                ("What is the problem?", ["A cut on a tire", "Low tire pressure", "A broken wheel"], 0,
                 "问题是什么？"),
                ("What will the mechanic do?", ["Repair the tire", "Install a new tire", "Inflate the tire"], 1,
                 "机务要做什么？"),
                ("Where is the torque value?", ["In the AMM", "In the IPC", "In the SRM"], 0,
                 "力矩值在哪里？"),
            ]))

    # ---------- 2. 液压压力低 ----------
    systems = [
        ("hydraulic system", "液压系统"),
        ("fuel system", "燃油系统"),
        ("pneumatic system", "气源系统"),
        ("electrical system", "电气系统"),
    ]
    for en, zh in systems:
        items.append(D(
            scene="系统故障 · 压力低",
            topic="system",
            lines=[
                ("A", "The %s pressure is low." % en, "%s压力低。" % zh),
                ("B", "Open the valve and do a test.", "打开活门并做测试。"),
                ("A", "The pressure is normal now.", "现在压力正常了。"),
                ("B", "Good. Write the result in the log book.", "好，把结果写进记录本。"),
            ],
            qs=[
                ("What is the problem?", ["Low pressure", "High pressure", "High temperature"], 0,
                 "问题是什么？"),
                ("What is the first action?", ["Open the valve and do a test", "Stop the engine", "Replace the pump"], 0,
                 "第一个动作是什么？"),
                ("Where do you write the result?", ["In the log book", "On the panel", "In the tire"], 0,
                 "结果写在哪里？"),
            ]))

    # ---------- 3. 燃油渗漏 ----------
    places = [
        ("near the right wing", "右机翼附近"),
        ("near the left wing", "左机翼附近"),
        ("under the center tank", "中央油箱下方"),
        ("at the fuel panel", "燃油面板处"),
    ]
    for en, zh in places:
        items.append(D(
            scene="燃油渗漏 · 安全处置",
            topic="safety",
            lines=[
                ("A", "There is a fuel leak %s." % en, "%s有燃油渗漏。" % zh),
                ("B", "Put a container below the leak.", "在渗漏处下面放一个容器。"),
                ("A", "Should I connect the ground cable?", "我需要连接接地线吗？"),
                ("B", "Yes. Connect it before you do the work.", "需要，工作前先接好。"),
            ],
            qs=[
                ("What is the problem?", ["A fuel leak", "A hydraulic leak", "An oil leak"], 0,
                 "问题是什么？"),
                ("What do you put below the leak?", ["A container", "A cloth", "A tire"], 0,
                 "渗漏处下面放什么？"),
                ("When do you connect the ground cable?", ["Before the work", "After the work", "During the test"], 0,
                 "什么时候连接地线？"),
            ]))

    # ---------- 4. BITE 测试 ----------
    units = [
        ("fuel pump", "燃油泵", "28"),
        ("hydraulic pump", "液压泵", "29"),
        ("air conditioning pack", "空调组件", "21"),
        ("landing gear actuator", "起落架作动筒", "32"),
    ]
    for en, zh, ch in units:
        items.append(D(
            scene="排故 · BITE 测试",
            topic="system",
            lines=[
                ("A", "Do a BITE test on the %s." % en, "对%s做一次 BITE 测试。" % zh),
                ("B", "The test shows a fault code.", "测试显示一个故障代码。"),
                ("A", "Which document shows the fault code?", "哪个文件能查到故障代码？"),
                ("B", "The TSM. Chapter %s." % ch, "TSM，第%s章。" % ch),
            ],
            qs=[
                ("What test does the mechanic do?", ["A BITE test", "A pressure test", "A leak test"], 0,
                 "机务做什么测试？"),
                ("What does the test show?", ["A fault code", "A torque value", "A fuel level"], 0,
                 "测试显示什么？"),
                ("Which document is used?", ["The TSM", "The IPC", "The SRM"], 0,
                 "使用哪个文件？"),
            ]))

    # ---------- 5. 紧固件力矩 ----------
    fasteners = [
        ("the panel bolts", "面板螺栓", "25"),
        ("the pump nuts", "泵螺母", "18"),
        ("the actuator bolts", "作动筒螺栓", "30"),
        ("the access door screws", "检修门螺钉", "8"),
    ]
    for en, zh, val in fasteners:
        items.append(D(
            scene="施工 · 力矩与工具",
            topic="tool",
            lines=[
                ("A", "Tighten %s." % en, "拧紧%s。" % zh),
                ("B", "What torque do I use?", "用多大力矩？"),
                ("A", "Use %s newton meters." % val, "用 %s 牛米。" % val),
                ("B", "I will use a calibrated torque wrench.", "我会用校准过的力矩扳手。"),
            ],
            qs=[
                ("What torque value is used?", [val + " newton meters", "50 newton meters", "5 newton meters"], 0,
                 "使用多大力矩？"),
                ("Which tool does the mechanic use?", ["A torque wrench", "A multimeter", "A borescope"], 0,
                 "机务用什么工具？"),
            ]))

    # ---------- 6. 滑油勤务 ----------
    qty = [("one liter", "一升"), ("two liters", "两升"), ("half a liter", "半升")]
    for en, zh in qty:
        items.append(D(
            scene="勤务 · 加滑油",
            topic="procedure",
            lines=[
                ("A", "The oil level is low.", "滑油液位低。"),
                ("B", "Add %s of oil." % en, "加%s滑油。" % zh),
                ("A", "Do I need to run the engine?", "需要试车吗？"),
                ("B", "Yes. Run it for one minute and check the level again.",
                 "需要，运转一分钟后再检查液位。"),
            ],
            qs=[
                ("What is the problem?", ["The oil level is low", "The oil is hot", "The oil is dirty"], 0,
                 "问题是什么？"),
                ("How much oil do you add?", [en.capitalize(), "Ten liters", "No oil"], 0,
                 "加多少滑油？"),
                ("What do you do after the servicing?", ["Run the engine and check again", "Close the panel", "Fill the fuel tank"], 0,
                 "勤务后做什么？"),
            ]))

    # ---------- 7. 警告灯 ----------
    msgs = [("high temperature", "高温"), ("low pressure", "压力低"), ("no flow", "无流量")]
    for en, zh in msgs:
        items.append(D(
            scene="驾驶舱/面板警告",
            topic="system",
            lines=[
                ("A", "There is a WARNING light on the panel.", "面板上有一个 WARNING 灯亮。"),
                ("B", "Stop the test and read the message.", "停止测试，读一下信息。"),
                ("A", "The message says %s." % en, "信息显示%s。" % zh),
                ("B", "Let the system cool down before you touch it.", "先让系统冷却再接触。"),
            ],
            qs=[
                ("What light is on?", ["A WARNING light", "A green light", "A reading light"], 0,
                 "什么灯亮了？"),
                ("What does the message say?", [en.capitalize(), "No message", "A fault code"], 0,
                 "信息说了什么？"),
                ("What must you do before you touch the system?", ["Let it cool down", "Add oil", "Start the engine"], 0,
                 "接触系统前要做什么？"),
            ]))

    # ---------- 8. 查手册 ----------
    docs = [
        ("the valve", "活门", "AMM", "29"),
        ("the pump", "泵", "AMM", "29"),
        ("the wiring", "线路", "WDM", "20"),
        ("the landing gear", "起落架", "AMM", "32"),
    ]
    for en, zh, doc, ch in docs:
        items.append(D(
            scene="查手册 · 不确定时",
            topic="document",
            lines=[
                ("A", "I cannot find the procedure for %s." % en, "我找不到%s的施工步骤。" % zh),
                ("B", "Look in the %s, chapter %s." % (doc, ch), "查 %s 第 %s 章。" % (doc, ch)),
                ("A", "The chapter is not clear.", "这一章看不明白。"),
                ("B", "Ask the engineer for help.", "请工程师帮忙。"),
            ],
            qs=[
                ("Which document does the lead give?", [doc, "The IPC", "The SRM"], 0,
                 "负责人让查哪个文件？"),
                ("What does the mechanic do when the chapter is not clear?",
                 ["Ask the engineer", "Stop the work", "Sign the release"], 0,
                 "看不明白时怎么办？"),
            ]))

    # ---------- 9. 工具校准 ----------
    tools = [
        ("torque wrench", "力矩扳手", "tool room"),
        ("multimeter", "万用表", "tool room"),
        ("pressure gauge", "压力表", "tool room"),
        ("borescope", "孔探仪", "tool room"),
    ]
    for en, zh, room in tools:
        items.append(D(
            scene="工具管理 · 校准",
            topic="tool",
            lines=[
                ("A", "The %s is out of calibration." % en, "%s过期未校准。" % zh),
                ("B", "Do not use it. Get the calibrated one.", "不要用它，去拿校准过的。"),
                ("A", "The calibrated one is in the tool room.", "校准过的在工具间。"),
                ("B", "Sign for it and bring it here.", "签领后拿过来。"),
            ],
            qs=[
                ("What is wrong with the tool?", ["It is out of calibration", "It is too heavy", "It is new"], 0,
                 "工具怎么了？"),
                ("Where is the calibrated tool?", ["In the tool room", "On the aircraft", "In the office"], 0,
                 "校准过的工具在哪？"),
                ("What must the mechanic do with the tool?", ["Sign for it", "Throw it away", "Paint it"], 0,
                 "机务要办什么手续？"),
            ]))

    # ---------- 10. 裂纹 ----------
    spots = [
        ("near the rivet hole", "铆钉孔附近", "five"),
        ("on the skin panel", "蒙皮面板上", "eight"),
        ("at the frame", "框架处", "twelve"),
    ]
    for en, zh, val in spots:
        items.append(D(
            scene="结构检查 · 裂纹",
            topic="structure",
            lines=[
                ("A", "I see a crack %s." % en, "我在%s看到一条裂纹。" % zh),
                ("B", "Measure the crack length.", "测量裂纹长度。"),
                ("A", "It is %s millimeters long." % val, "长 %s 毫米。" % val),
                ("B", "That is out of limits. Replace the part.", "超出限制，更换部件。"),
            ],
            qs=[
                ("What does the mechanic find?", ["A crack", "A leak", "A dent"], 0,
                 "机务发现了什么？"),
                ("How long is the crack?", [val.capitalize() + " millimeters", "One millimeter", "Twenty millimeters"], 0,
                 "裂纹多长？"),
                ("What is the decision?", ["Replace the part", "Repair the crack", "No action"], 0,
                 "结论是什么？"),
            ]))

    # ---------- 11. 氧气勤务 ----------
    fills = [("one thousand eight hundred", "1800", "一千八百"), ("two thousand", "2000", "两千")]
    for en, psi, zh in fills:
        items.append(D(
            scene="勤务 · 氧气瓶",
            topic="safety",
            lines=[
                ("A", "Fill the oxygen cylinder to the correct pressure.", "把氧气瓶充到正确压力。"),
                ("B", "What is the limit?", "限制是多少？"),
                ("A", "%s psi." % en.capitalize(), "%s psi。" % psi),
                ("B", "Wear gloves and eye protection.", "戴手套和护目镜。"),
            ],
            qs=[
                ("What is the pressure limit?", [psi + " psi", "800 psi", "3000 psi"], 0,
                 "压力限制是多少？"),
                ("What protective equipment is needed?", ["Gloves and eye protection", "A helmet", "Nothing"], 0,
                 "需要什么防护？"),
            ]))

    # ---------- 12. 放行签字 ----------
    works = [("brake", "刹车"), ("landing light", "着陆灯"), ("fuel pump", "燃油泵")]
    for en, zh in works:
        items.append(D(
            scene="完工 · 放行签字",
            topic="document",
            lines=[
                ("A", "The %s work is complete. Can you sign the release?" % en, "%s工作完成了，可以签放行吗？" % zh),
                ("B", "Not yet. Do the final check first.", "还不行，先做最终检查。"),
                ("A", "I finished the check. No defects found.", "检查完了，没有发现缺陷。"),
                ("B", "Good. I will sign it now.", "好，我现在签。"),
            ],
            qs=[
                ("What does the mechanic ask for?", ["A release signature", "More tools", "A new part"], 0,
                 "机务在要什么？"),
                ("What must be done before the signature?", ["The final check", "A test flight", "A fuel drain"], 0,
                 "签字前要做什么？"),
                ("What is the result of the check?", ["No defects found", "A crack found", "A leak found"], 0,
                 "检查结果如何？"),
            ]))

    # ================= 新增场景模板 =================

    # ---------- 13. 起落架收放测试 ----------
    gears = [("main landing gear", "主起落架"), ("nose landing gear", "前起落架"),
             ("landing gear doors", "起落架舱门")]
    for en, zh in gears:
        items.append(D(
            scene="功能测试 · 收放",
            topic="procedure",
            lines=[
                ("A", "We will do a retraction test on the %s." % en, "我们要对%s做收放测试。" % zh),
                ("B", "Make sure the aircraft is on jacks.", "确认飞机已在千斤顶上。"),
                ("A", "The aircraft is on jacks and the safety pins are installed.",
                 "飞机已上架，安全销已装好。"),
                ("B", "Remove the safety pins before the test.", "测试前把安全销拔掉。"),
                ("A", "The test is complete. All locks are engaged.", "测试完成，所有锁都上锁了。"),
                ("B", "Write the result in the task card.", "把结果写进工卡。"),
            ],
            qs=[
                ("What test does the team do?", ["A retraction test", "A pressure test", "A leak test"], 0,
                 "团队做什么测试？"),
                ("What must be done before the test?", ["Remove the safety pins", "Add fuel", "Start the engine"], 0,
                 "测试前要做什么？"),
                ("Where is the result written?", ["In the task card", "On the tire", "In the IPC"], 0,
                 "结果写在哪里？"),
            ]))

    # ---------- 14. APU 启动失败 ----------
    apu_causes = [
        ("the battery voltage is low", "电瓶电压低", "Charge the battery"),
        ("there is no fuel pressure", "没有燃油压力", "Open the fuel valve"),
        ("the inlet door is closed", "进气门是关的", "Open the inlet door"),
    ]
    for cause, zh, fix in apu_causes:
        items.append(D(
            scene="APU · 启动失败",
            topic="system",
            lines=[
                ("A", "The APU does not start.", "APU 启动不了。"),
                ("B", "Check the cause first.", "先检查原因。"),
                ("A", "I found that %s." % cause, "我发现%s。" % zh),
                ("B", "%s and try again." % fix, "%s，然后再试。" % fix),
                ("A", "The APU starts normally now.", "现在 APU 正常启动了。"),
            ],
            qs=[
                ("What is the problem?", ["The APU does not start", "The engine is hot", "The gear is down"], 0,
                 "问题是什么？"),
                ("What is the cause?", [cause.capitalize(), "A cracked window", "A flat tire"], 0,
                 "原因是什么？"),
                ("What is the correct action?", [fix, "Stop all work", "Replace the APU"], 0,
                 "正确处置是什么？"),
            ]))

    # ---------- 15. 发动机振动高 ----------
    vib = [("left engine", "左发", "two units", "两个单位"),
           ("right engine", "右发", "three units", "三个单位")]
    for en, zh, val, zhv in vib:
        items.append(D(
            scene="发动机 · 振动高",
            topic="system",
            lines=[
                ("A", "The %s vibration is high." % en, "%s振动值高。" % zh),
                ("B", "How high is it?", "高到多少？"),
                ("A", "It is %s above the limit." % val, "超出限制%s。" % zhv),
                ("B", "Do a fan balance check.", "做一次风扇平衡检查。"),
                ("A", "I will write the result in the engine log.", "我会把结果写进发动机记录本。"),
            ],
            qs=[
                ("Which engine has high vibration?", [en.capitalize(), "The APU", "Both engines"], 0,
                 "哪台发动机振动高？"),
                ("What check does the lead ask for?", ["A fan balance check", "A fuel check", "A tire check"], 0,
                 "负责人要求做什么检查？"),
                ("Where is the result written?", ["In the engine log", "In the IPC", "On the panel"], 0,
                 "结果写在哪里？"),
            ]))

    # ---------- 16. 除冰 ----------
    surfaces = [("the wings", "机翼"), ("the tail", "尾翼"), ("the fuselage", "机身")]
    fluids = [("Type I", "I 型液"), ("Type II", "II 型液"), ("Type IV", "IV 型液")]
    for i, (surf, surfzh) in enumerate(surfaces):
        fl, flzh = fluids[i]
        items.append(D(
            scene="冬季运行 · 除冰",
            topic="safety",
            lines=[
                ("A", "There is ice on %s." % surf, "%s上有冰。" % surfzh),
                ("B", "Remove the ice before departure.", "起飞前除冰。"),
                ("A", "Which fluid do we use?", "用哪种除冰液？"),
                ("B", "Use %s and check the holdover time." % fl, "用%s，并检查保持时间。" % flzh),
                ("A", "The surfaces are clean now.", "现在表面已干净。"),
            ],
            qs=[
                ("What is the problem?", ["Ice on the surfaces", "A fuel leak", "Low pressure"], 0,
                 "问题是什么？"),
                ("Which fluid is used?", [fl, "Engine oil", "Hydraulic fluid"], 0,
                 "用哪种液体？"),
                ("What must be checked after de-icing?", ["The holdover time", "The tire pressure", "The oil level"], 0,
                 "除冰后要检查什么？"),
            ]))

    # ---------- 17. 舱门封严 ----------
    doors = [("the forward cabin door", "前客舱门"), ("the aft cabin door", "后客舱门"),
             ("the cargo door", "货舱门")]
    for en, zh in doors:
        items.append(D(
            scene="舱门 · 封严损坏",
            topic="structure",
            lines=[
                ("A", "The seal on %s is damaged." % en, "%s的封严损坏了。" % zh),
                ("B", "Can the door close and lock?", "门能关闭上锁吗？"),
                ("A", "Yes, but there is a small gap.", "能，但有一条小缝。"),
                ("B", "Replace the seal. Do not pressurize the cabin.", "更换封严，不要给客舱增压。"),
            ],
            qs=[
                ("What is damaged?", ["A door seal", "A tire", "A window"], 0,
                 "什么损坏了？"),
                ("Can the door close?", ["Yes, but with a small gap", "No, it is jammed", "Yes, with no gap"], 0,
                 "门能关上吗？"),
                ("What is the instruction about the cabin?", ["Do not pressurize it", "Heat it", "Fill it with fuel"], 0,
                 "关于客舱的指示是什么？"),
            ]))

    # ---------- 18. 电瓶充电 ----------
    batts = [("the main battery", "主电瓶", "24 volts", "24 伏"),
             ("the APU battery", "APU 电瓶", "25.5 volts", "25.5 伏")]
    for en, zh, v, vzh in batts:
        items.append(D(
            scene="电源 · 电瓶充电",
            topic="system",
            lines=[
                ("A", "%s is discharged." % U(en), "%s没电了。" % zh),
                ("B", "Put it on charge and check the voltage.", "充电并检查电压。"),
                ("A", "The voltage is %s now." % v, "现在电压是%s。" % vzh),
                ("B", "Good. Install it and do a test.", "好，装上去做测试。"),
            ],
            qs=[
                ("What is the problem?", ["The battery is discharged", "The battery is hot", "The battery is new"], 0,
                 "问题是什么？"),
                ("What is the voltage after charging?", [v, "12 volts", "115 volts"], 0,
                 "充电后电压多少？"),
                ("What is done after charging?", ["Install it and do a test", "Throw it away", "Fill it with oil"], 0,
                 "充电后做什么？"),
            ]))

    # ---------- 19. 刹车磨损 ----------
    brakes = [("the left main wheel", "左主轮", "two millimeters", "两毫米"),
              ("the right main wheel", "右主轮", "three millimeters", "三毫米"),
              ("the nose wheel", "前轮", "one millimeter", "一毫米")]
    for en, zh, val, zhv in brakes:
        items.append(D(
            scene="机轮 · 刹车磨损",
            topic="structure",
            lines=[
                ("A", "The brake on %s is worn." % en, "%s的刹车磨损了。" % zh),
                ("B", "Measure the wear pin.", "测量磨损指示销。"),
                ("A", "The pin shows %s left." % val, "指示销还剩%s。" % zhv),
                ("B", "That is out of limits. Replace the brake unit.", "超出限制，更换刹车组件。"),
            ],
            qs=[
                ("What is worn?", ["The brake", "The tire", "The strut"], 0,
                 "什么磨损了？"),
                ("What is measured?", ["The wear pin", "The fuel level", "The oil pressure"], 0,
                 "测量的是什么？"),
                ("What is the decision?", ["Replace the brake unit", "Inflate the tire", "No action"], 0,
                 "结论是什么？"),
            ]))

    # ---------- 20. 轮胎气压 ----------
    press = [("180 psi", "180 psi"), ("200 psi", "200 psi"), ("210 psi", "210 psi")]
    wheels = [("left main wheel", "左主轮"), ("right main wheel", "右主轮"), ("nose wheel", "前轮")]
    for (p, pzh), (w, wzh) in zip(press, wheels):
        items.append(D(
            scene="勤务 · 轮胎气压",
            topic="procedure",
            lines=[
                ("A", "The %s pressure is low." % w, "%s气压低。" % wzh),
                ("B", "Service it to the correct pressure.", "充气到正确压力。"),
                ("A", "What is the correct pressure?", "正确压力是多少？"),
                ("B", "%s. Then check for leaks." % p, "%s，然后查漏。" % pzh),
            ],
            qs=[
                ("What is the problem?", ["Low tire pressure", "A flat tire", "A hot brake"], 0,
                 "问题是什么？"),
                ("What pressure is correct?", [p, "80 psi", "350 psi"], 0,
                 "正确压力是多少？"),
                ("What do you do after servicing?", ["Check for leaks", "Replace the wheel", "Start the engine"], 0,
                 "勤务后做什么？"),
            ]))

    # ---------- 21. 空速管/静压孔 ----------
    tubes = [("the left pitot tube", "左空速管", "blocked", "堵塞"),
             ("the right pitot tube", "右空速管", "damaged", "损坏"),
             ("the static port", "静压孔", "blocked", "堵塞")]
    for en, zh, issue, iszh in tubes:
        items.append(D(
            scene="大气数据 · 空速管",
            topic="system",
            lines=[
                ("A", "%s is %s." % (U(en), issue), "%s%s了。" % (zh, iszh)),
                ("B", "Cover it when the aircraft is on the ground.", "飞机在地面时要把它罩住。"),
                ("A", "I removed the cover before the flight.", "飞行前我拿掉了罩子。"),
                ("B", "Do a leak test and write the result.", "做一次气密测试并记录结果。"),
            ],
            qs=[
                ("What is the problem?", ["A pitot tube problem", "A fuel leak", "A brake problem"], 0,
                 "问题是什么？"),
                ("What must be done on the ground?", ["Cover the tube", "Heat the tube", "Paint the tube"], 0,
                 "在地面要做什么？"),
                ("What test is done?", ["A leak test", "A tire test", "A fire test"], 0,
                 "做什么测试？"),
            ]))

    # ---------- 22. 灯光故障 ----------
    lights = [("the landing light", "着陆灯"), ("the taxi light", "滑行灯"),
              ("the navigation light", "航行灯")]
    for en, zh in lights:
        items.append(D(
            scene="电气 · 灯光故障",
            topic="system",
            lines=[
                ("A", "%s does not come on." % U(en), "%s不亮。" % zh),
                ("B", "Check the lamp and the circuit breaker.", "检查灯泡和断路器。"),
                ("A", "The lamp is broken.", "灯泡坏了。"),
                ("B", "Replace the lamp and do a test.", "换灯泡并做测试。"),
            ],
            qs=[
                ("What does not work?", [en.capitalize(), "The APU", "The fuel pump"], 0,
                 "什么不工作？"),
                ("What is checked first?", ["The lamp and the circuit breaker", "The fuel tank", "The tire"], 0,
                 "先检查什么？"),
                ("What is the fault?", ["A broken lamp", "A cracked skin", "A low oil level"], 0,
                 "故障是什么？"),
            ]))

    # ---------- 23. 客舱厨房设备 ----------
    galley = [("the coffee maker", "咖啡机"), ("the oven", "烤箱")]
    for en, zh in galley:
        items.append(D(
            scene="客舱 · 厨房设备",
            topic="system",
            lines=[
                ("A", "%s does not work." % U(en), "%s不工作。" % zh),
                ("B", "Is the galley power switch on?", "厨房电源开关开了吗？"),
                ("A", "Yes, but there is no power.", "开了，但没有电。"),
                ("B", "Write a defect report and tag it.", "写缺陷报告并挂牌。"),
            ],
            qs=[
                ("What is the problem?", ["Galley equipment does not work", "A door is open", "A tire is flat"], 0,
                 "问题是什么？"),
                ("What is checked first?", ["The power switch", "The fuel valve", "The brake"], 0,
                 "先检查什么？"),
                ("What must the mechanic do?", ["Write a defect report and tag it", "Repair it himself", "Ignore it"], 0,
                 "机务要做什么？"),
            ]))

    # ---------- 24. 货舱装载 ----------
    cargo = [("the forward cargo compartment", "前货舱"), ("the aft cargo compartment", "后货舱")]
    for en, zh in cargo:
        items.append(D(
            scene="货运 · 装载检查",
            topic="procedure",
            lines=[
                ("A", "The cargo in %s is not tied down." % en, "%s的货物没有系留。" % zh),
                ("B", "Tie it down before you close the door.", "关门之前把它系留好。"),
                ("A", "The load is tied down now.", "货物已系留好。"),
                ("B", "Check the weight and balance sheet.", "检查载重平衡表。"),
            ],
            qs=[
                ("What is the problem?", ["The cargo is not tied down", "The door is broken", "The floor is wet"], 0,
                 "问题是什么？"),
                ("What is done before closing the door?", ["Tie down the cargo", "Add fuel", "Start the APU"], 0,
                 "关门之前做什么？"),
                ("What document is checked?", ["The weight and balance sheet", "The IPC", "The WDM"], 0,
                 "检查什么文件？"),
            ]))

    # ---------- 25. 加油 ----------
    tanks = [("the left wing tank", "左机翼油箱"), ("the right wing tank", "右机翼油箱"),
             ("the center tank", "中央油箱")]
    for en, zh in tanks:
        items.append(D(
            scene="勤务 · 加油",
            topic="safety",
            lines=[
                ("A", "Fill %s to the correct level." % en, "把%s加到正确油量。" % zh),
                ("B", "Connect the ground cable first.", "先接好接地线。"),
                ("A", "The tank is full. The quantity is correct.", "油箱已满，油量正确。"),
                ("B", "Close the cap and remove the equipment.", "盖上加油盖，撤走设备。"),
            ],
            qs=[
                ("What must be done before refueling?", ["Connect the ground cable", "Start the engine", "Close the doors"], 0,
                 "加油前要做什么？"),
                ("What is checked after refueling?", ["The fuel quantity", "The tire pressure", "The oil level"], 0,
                 "加油后检查什么？"),
                ("What is done at the end?", ["Close the cap and remove the equipment", "Open the valve", "Drain the tank"], 0,
                 "最后做什么？"),
            ]))

    # ---------- 26. 液压油污染 ----------
    for en, zh in [("the hydraulic fluid", "液压油"), ("the reservoir filter", "油箱滤芯")]:
        items.append(D(
            scene="液压 · 油液污染",
            topic="system",
            lines=[
                ("A", "The sample of %s looks dirty." % en, "%s的油样看起来脏。" % zh),
                ("B", "Do a contamination test.", "做一次污染度测试。"),
                ("A", "The test shows the fluid is out of limits.", "测试显示油液超限。"),
                ("B", "Flush the system and replace the filter.", "冲洗系统并更换滤芯。"),
            ],
            qs=[
                ("What is the problem?", ["The fluid is dirty", "The fluid is hot", "The fluid is new"], 0,
                 "问题是什么？"),
                ("What test is done?", ["A contamination test", "A pressure test", "A fire test"], 0,
                 "做什么测试？"),
                ("What is the corrective action?", ["Flush the system and replace the filter", "Add more fluid", "Do nothing"], 0,
                 "纠正措施是什么？"),
            ]))

    # ---------- 27. 滑油消耗 ----------
    for en, zh, val, zhv in [("left engine", "左发", "one quart", "一夸脱"),
                             ("right engine", "右发", "two quarts", "两夸脱")]:
        items.append(D(
            scene="发动机 · 滑油消耗",
            topic="system",
            lines=[
                ("A", "The %s uses too much oil." % en, "%s滑油消耗过大。" % zh),
                ("B", "How much did you add?", "你加了多少？"),
                ("A", "I added %s per flight." % val, "每班加了%s。" % zhv),
                ("B", "Check for leaks and write it in the log.", "查漏并记录。" % ()),
            ],
            qs=[
                ("What is the problem?", ["High oil consumption", "High fuel consumption", "Low tire pressure"], 0,
                 "问题是什么？"),
                ("How much oil is added?", [val.capitalize() + " per flight", "Ten liters", "No oil"], 0,
                 "每班加多少滑油？"),
                ("What is the next step?", ["Check for leaks and write it in the log", "Replace the engine", "Fly again"], 0,
                 "下一步做什么？"),
            ]))

    # ---------- 28. 风扇叶片检查 ----------
    fans = [("left engine", "左发", "a small nick", "一个小缺口"),
            ("right engine", "右发", "a bent blade", "一片叶片弯曲"),
            ("left engine", "左发", "a crack at the root", "叶根处裂纹")]
    for en, zh, dmg, dzh in fans:
        items.append(D(
            scene="发动机 · 风扇叶片",
            topic="structure",
            lines=[
                ("A", "During the inspection of the %s fan, I found %s." % (en, dmg),
                 "检查%s风扇时我发现%s。" % (zh, dzh)),
                ("B", "Compare it with the limits in the manual.", "对照手册的限制。"),
                ("A", "It is within the limits.", "在限制以内。"),
                ("B", "Blend it and record the result.", "打磨修整并记录结果。"),
            ],
            qs=[
                ("What was found?", [dmg.capitalize(), "A tire cut", "A fuel leak"], 0,
                 "发现了什么？"),
                ("What is compared with the manual?", ["The damage", "The fuel level", "The oil pressure"], 0,
                 "与手册对照什么？"),
                ("What is done with the blade?", ["Blend it and record the result", "Paint it", "Remove the engine"], 0,
                 "叶片怎么处理？"),
            ]))

    # ---------- 29. 雷击检查 ----------
    for en, zh in [("the left wing tip", "左翼尖"), ("the radome", "雷达罩")]:
        items.append(D(
            scene="结构 · 雷击检查",
            topic="structure",
            lines=[
                ("A", "I found lightning strike damage on %s." % en, "%s上有雷击损伤。" % zh),
                ("B", "Do not touch it. Call the engineer.", "别碰它，叫工程师来。"),
                ("A", "The engineer will do a special inspection.", "工程师会做特殊检查。"),
                ("B", "Write the finding in the defect log.", "把发现写进缺陷记录。"),
            ],
            qs=[
                ("What damage is found?", ["Lightning strike damage", "Bird strike damage", "A tire cut"], 0,
                 "发现什么损伤？"),
                ("What must the mechanic do first?", ["Call the engineer", "Repair it", "Paint it"], 0,
                 "机务首先做什么？"),
                ("Where is the finding written?", ["In the defect log", "In the IPC", "On the panel"], 0,
                 "发现写在哪里？"),
            ]))

    # ---------- 30. 鸟击检查 ----------
    for en, zh in [("the leading edge", "前缘"), ("the windshield", "风挡")]:
        items.append(D(
            scene="结构 · 鸟击检查",
            topic="structure",
            lines=[
                ("A", "The crew reported a bird strike on %s." % en, "机组报告%s遭到鸟击。" % zh),
                ("B", "Inspect the area before the next flight.", "下一班前检查该区域。"),
                ("A", "There is a small dent but no crack.", "有一个小凹坑，但没有裂纹。"),
                ("B", "Record it and get the engineer to approve.", "记录下来并请工程师批准。"),
            ],
            qs=[
                ("What did the crew report?", ["A bird strike", "A tire burst", "A fuel leak"], 0,
                 "机组报告了什么？"),
                ("What is inspected?", ["The strike area", "The fuel tank", "The cargo hold"], 0,
                 "检查哪里？"),
                ("What is found?", ["A small dent, no crack", "A big crack", "A fire"], 0,
                 "发现了什么？"),
            ]))

    # ---------- 31. 起落架减震支柱 ----------
    for en, zh, part, pzh in [("main strut", "主起落架支柱", "the nitrogen pressure", "氮气压力"),
                              ("nose strut", "前起落架支柱", "the oil level", "油位")]:
        items.append(D(
            scene="起落架 · 减震支柱勤务",
            topic="procedure",
            lines=[
                ("A", "The %s looks low." % en, "%s看起来偏低。" % zh),
                ("B", "Check %s first." % part, "先检查%s。" % pzh),
                ("A", "It is below the limit.", "低于限制。"),
                ("B", "Service it and check the pressure again.", "勤务后再检查一次压力。"),
            ],
            qs=[
                ("Which part looks low?", [en.capitalize(), "The tire", "The flap"], 0,
                 "哪个部件偏低？"),
                ("What is checked first?", [part.capitalize(), "The fuel", "The brake"], 0,
                 "先检查什么？"),
                ("What is done after servicing?", ["Check the pressure again", "Start the engine", "Close the door"], 0,
                 "勤务后做什么？"),
            ]))

    # ---------- 32. 顶升安全 ----------
    for en, zh in [("the main jack point", "主顶升点"), ("the nose jack point", "前顶升点")]:
        items.append(D(
            scene="安全 · 顶升作业",
            topic="safety",
            lines=[
                ("A", "We must lift the aircraft at %s." % en, "我们必须在%s顶升飞机。" % zh),
                ("B", "Put the wheel chocks in place first.", "先把轮挡放好。"),
                ("A", "The chocks are in place and the jack is under the point.", "轮挡放好了，千斤顶已到位。"),
                ("B", "Lift slowly and watch the level.", "缓慢顶升并观察水平。"),
            ],
            qs=[
                ("What must be done before lifting?", ["Put the chocks in place", "Remove the fuel", "Open the door"], 0,
                 "顶升前要做什么？"),
                ("Where is the jack?", ["Under the jack point", "On the wing", "Near the door"], 0,
                 "千斤顶在哪？"),
                ("How is the aircraft lifted?", ["Slowly and watch the level", "Quickly", "By two people pulling"], 0,
                 "怎么顶升？"),
            ]))

    # ---------- 33. 火警测试 ----------
    for en, zh in [("the engine fire test", "发动机火警测试"), ("the APU fire test", "APU 火警测试")]:
        items.append(D(
            scene="驾驶舱 · 火警测试",
            topic="safety",
            lines=[
                ("A", "Do %s before the flight." % en, "飞行前做%s。" % zh),
                ("B", "The warning light and the bell come on.", "警告灯和警铃都亮了。"),
                ("A", "The test passes.", "测试通过。"),
                ("B", "Reset the system and record the test.", "复位系统并记录测试。"),
            ],
            qs=[
                ("What test is done?", [en.capitalize(), "A fuel test", "A tire test"], 0,
                 "做什么测试？"),
                ("What comes on during the test?", ["The warning light and the bell", "The engine", "The pump"], 0,
                 "测试中什么亮/响？"),
                ("What is done after the test?", ["Reset the system and record it", "Start the engine", "Open the valve"], 0,
                 "测试后做什么？"),
            ]))

    # ---------- 34. 应急设备 ----------
    for en, zh in [("the emergency slide", "应急滑梯"), ("the life vest", "救生衣")]:
        items.append(D(
            scene="客舱 · 应急设备",
            topic="safety",
            lines=[
                ("A", "%s has passed the expiry date." % U(en), "%s已过有效期。" % zh),
                ("B", "Tag it and replace it.", "挂牌并更换。"),
                ("A", "The new one is installed.", "新的已装好。"),
                ("B", "Record the part number and the date.", "记录件号和日期。"),
            ],
            qs=[
                ("What is the problem?", ["The equipment is out of date", "The equipment is new", "The equipment is missing"], 0,
                 "问题是什么？"),
                ("What is done with the old item?", ["Tag it and replace it", "Keep it", "Repair it"], 0,
                 "旧的怎么处理？"),
                ("What is recorded?", ["The part number and the date", "The fuel level", "The tire pressure"], 0,
                 "记录什么？"),
            ]))

    # ---------- 35. 交接班 ----------
    handover = [("a fuel leak", "燃油渗漏", "open"), ("a brake problem", "刹车问题", "closed"),
                ("a light fault", "灯光故障", "waiting for parts")]
    for en, zh, state in handover:
        items.append(D(
            scene="交接班 · 工作状态",
            topic="document",
            lines=[
                ("A", "Before you go, hand over the work.", "下班前把工作交接一下。"),
                ("B", "There is %s on the aircraft." % en, "飞机上有一个%s。" % zh),
                ("A", "What is the status?", "状态如何？"),
                ("B", "The status is %s." % state, "状态是 %s。" % state),
                ("A", "Write it in the handover book.", "写进交接班记录本。"),
            ],
            qs=[
                ("What is handed over?", [en.capitalize(), "A new tool", "A passenger list"], 0,
                 "交接什么？"),
                ("What is the status?", [state.capitalize(), "Finished", "Unknown"], 0,
                 "状态如何？"),
                ("Where is it written?", ["In the handover book", "In the IPC", "On the tire"], 0,
                 "写在哪里？"),
            ]))

    # ---------- 36. 工卡签署 ----------
    cards = [("the inspection task", "检查工卡", "the engineer"), ("the repair task", "修理工卡", "the certifying staff"),
             ("the servicing task", "勤务工卡", "the lead mechanic")]
    for en, zh, who in cards:
        items.append(D(
            scene="记录 · 工卡签署",
            topic="document",
            lines=[
                ("A", "I finished %s." % en, "我完成了%s。" % zh),
                ("B", "Did you sign every step?", "每一步都签了吗？"),
                ("A", "Yes, but one step needs %s." % who, "签了，但有一步需要%s签。" % who),
                ("B", "%s must sign it before release." % U(who),
                 "放行前必须由%s签。" % who),
            ],
            qs=[
                ("Which task is finished?", [en.capitalize(), "A flight", "A refuel"], 0,
                 "完成了哪个工卡？"),
                ("Who must sign the step?", [who.capitalize(), "The pilot", "The passenger"], 0,
                 "哪一步由谁签？"),
                ("When must it be signed?", ["Before release", "After the flight", "Next week"], 0,
                 "什么时候必须签？"),
            ]))

    # ---------- 37. 牵引 ----------
    for en, zh in [("the tow bar", "拖杆"), ("the nose gear steering bypass pin", "前轮转弯旁通销")]:
        items.append(D(
            scene="地面 · 牵引作业",
            topic="procedure",
            lines=[
                ("A", "We will tow the aircraft to the hangar.", "我们要把飞机拖到机库。"),
                ("B", "Install %s first." % en, "先安装%s。" % zh),
                ("A", "It is installed. The steering is disconnected.", "装好了，转弯已断开。"),
                ("B", "Good. Tow slowly and use the headset.", "好，缓慢牵引并使用耳机通话。"),
            ],
            qs=[
                ("Where is the aircraft going?", ["To the hangar", "To the runway", "To the gate"], 0,
                 "飞机要去哪？"),
                ("What is installed first?", [en.capitalize(), "A new tire", "A fuel cap"], 0,
                 "先安装什么？"),
                ("How is the aircraft towed?", ["Slowly with the headset", "Quickly", "By hand"], 0,
                 "怎么牵引？"),
            ]))

    # ---------- 38. 地面电源 ----------
    for en, zh in [("the ground power unit", "地面电源车"), ("the external power receptacle", "外接电源插座")]:
        items.append(D(
            scene="地面 · 外部电源",
            topic="system",
            lines=[
                ("A", "Connect %s to the aircraft." % en, "把%s接到飞机上。" % zh),
                ("B", "Check the voltage before you connect it.", "接之前检查电压。"),
                ("A", "The voltage is 115 volts and the frequency is 400 hertz.",
                 "电压 115 伏，频率 400 赫兹。"),
                ("B", "Correct. Connect it and check the panel.", "正确，接上并检查面板。"),
            ],
            qs=[
                ("What is connected?", [en.capitalize(), "A fuel hose", "A tow bar"], 0,
                 "接的是什么？"),
                ("What is checked before connecting?", ["The voltage and frequency", "The tire pressure", "The oil level"], 0,
                 "接之前检查什么？"),
                ("What are the correct values?", ["115 volts and 400 hertz", "24 volts and 50 hertz", "220 volts and 60 hertz"], 0,
                 "正确数值是多少？"),
            ]))

    # ---------- 39. 空调组件故障 ----------
    for en, zh in [("the left pack", "左空调组件"), ("the right pack", "右空调组件")]:
        items.append(D(
            scene="空调 · 组件故障",
            topic="system",
            lines=[
                ("A", "%s shows a fault." % U(en), "%s显示故障。" % zh),
                ("B", "Do a BITE test and read the code.", "做 BITE 测试并读代码。"),
                ("A", "The code points to the valve.", "代码指向活门。"),
                ("B", "Replace the valve and test the pack.", "更换活门并测试组件。"),
            ],
            qs=[
                ("Which unit shows a fault?", [en.capitalize(), "The APU", "The gear"], 0,
                 "哪个组件显示故障？"),
                ("What is done first?", ["A BITE test", "A refuel", "A tire change"], 0,
                 "先做什么？"),
                ("What is replaced?", ["The valve", "The engine", "The wing"], 0,
                 "更换什么？"),
            ]))

    # ---------- 40. 防冰活门 ----------
    for en, zh in [("the left anti-ice valve", "左防冰活门"), ("the right anti-ice valve", "右防冰活门")]:
        items.append(D(
            scene="防冰 · 活门故障",
            topic="system",
            lines=[
                ("A", "%s does not open." % U(en), "%s打不开。" % zh),
                ("B", "Check the circuit breaker and the signal.", "检查断路器和信号。"),
                ("A", "The signal is correct but the valve does not move.", "信号正常但活门不动。"),
                ("B", "Replace the valve and do an operational test.", "更换活门并做操作测试。"),
            ],
            qs=[
                ("What is the problem?", ["The anti-ice valve does not open", "The fuel valve is open", "The door is open"], 0,
                 "问题是什么？"),
                ("What is checked first?", ["The circuit breaker and the signal", "The tire", "The fuel level"], 0,
                 "先检查什么？"),
                ("What is done after replacement?", ["An operational test", "A refuel", "A tow"], 0,
                 "更换后做什么？"),
            ]))

    # ================= 编号 + 合并 =================
    out = []
    for i, it in enumerate(items, start=1):
        lines = [{"sp": sp, "t": t} for sp, t, _ in it["lines"]]
        script = "\n".join("%s: %s" % (sp, t) for sp, t, _ in it["lines"])
        zh = "\n".join(z for _, _, z in it["lines"])
        qs = []
        for j, (q, opts, a, zq) in enumerate(it["qs"]):
            k = (i + j) % len(opts)
            ropts = opts[k:] + opts[:k]
            ans = (a - k) % len(opts)
            qs.append({"q": q, "opts": ropts, "ans": ans, "zhq": zq})
        out.append({
            "id": 1000 + i,
            "kind": "dialog",
            "topic": it["topic"],
            "scene": it["scene"],
            "lines": lines,
            "script": script,
            "zh": zh,
            "qs": qs,
            "audio": "audio/D%03d.mp3" % i,
        })

    p = os.path.join(BASE, "listening_dialogues.json")
    io.open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(out, ensure_ascii=False, indent=1))
    nq = sum(len(x["qs"]) for x in out)
    print("dialogues", len(out), "questions", nq, "bytes", os.path.getsize(p))
    print("topics", dict(Counter(x["topic"] for x in out)))
    print("lines avg", round(sum(len(x["lines"]) for x in out) / len(out), 1),
          "qs per dialog", round(nq / len(out), 2))


if __name__ == "__main__":
    build()

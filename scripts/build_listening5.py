# -*- coding: utf-8 -*-
"""v3.0 情景对话生成器：111 段互不相同的场景（不再只是换部件名）。
输出 D:\\DeepSeek\\caucm9\\listening_dialogues.json
结构: {id, kind:'dialog', topic, scene, lines:[{sp,t}], script, zh,
      qs:[{q, opts:[A,B,C], ans, zhq}], audio:'audio/Dxxx.mp3'}
每行数据: (scene, topic, key_en, prob_en, prob_zh, det_en, det_zh, act_en, act_zh, doc)
"""
import io, json, os, sys

BASE = r"D:\DeepSeek\caucm9"

R = []
def add(scene, topic, key, prob, probz, det, detz, act, actz, doc):
    R.append(dict(scene=scene, topic=topic, key=key, prob=prob, probz=probz,
                  det=det, detz=detz, act=act, actz=actz, doc=doc))

# ---------------- 1 轮胎割伤 ----------------
add("绕机检查 · 轮胎割伤", "procedure", "a cut on a tire",
    "I found a cut on the left main landing gear tire.",
    "我发现左主起落架轮胎上有一道割伤。",
    "The cut is two millimeters deep, and the cord is not visible.",
    "割伤深两毫米，看不到帘线。",
    "remove the wheel and install a new tire", "拆下机轮，装一个新轮胎", "AMM")
add("绕机检查 · 轮胎割伤", "procedure", "a tire with low pressure",
    "The pressure of the right main tire is one hundred and sixty psi.",
    "右主轮胎压力只有 160 psi。",
    "The limit is two hundred psi, so the tire is under-inflated.",
    "标准是 200 psi，所以轮胎气压不足。",
    "inflate the tire to two hundred psi and check for leaks", "把轮胎充到 200 psi，然后查漏", "AMM")
add("绕机检查 · 轮胎割伤", "procedure", "a flat spot on a tire",
    "I found a flat spot on the nose tire.",
    "我发现前轮轮胎上有一块平斑。",
    "The flat spot is thirty millimeters long, so the tire must come off.",
    "平斑长 30 毫米，轮胎必须拆下。",
    "replace the nose tire and do a pressure check", "换前轮轮胎并做压力检查", "AMM")

# ---------------- 2 系统故障 · 压力低 ----------------
add("系统故障 · 压力低", "system", "low hydraulic pressure",
    "The hydraulic system pressure is one thousand eight hundred psi.",
    "液压系统压力只有 1800 psi。",
    "The normal value is three thousand psi.",
    "正常值是 3000 psi。",
    "open the crossfeed valve and do the test again", "打开交输活门再做一次测试", "AMM")
add("系统故障 · 压力低", "system", "a fuel boost pump that does not run",
    "The left fuel boost pump does not run.",
    "左燃油增压泵不转。",
    "The circuit breaker is closed, so the pump is faulty.",
    "断路器是闭合的，所以是泵本身故障。",
    "replace the boost pump and do an operational test", "更换增压泵并做工作测试", "FIM")
add("系统故障 · 压力低", "system", "low pneumatic pressure",
    "The pneumatic pressure is low on the right side.",
    "右侧气源压力低。",
    "The gauge shows eighteen psi, and the limit is forty psi.",
    "压力表显示 18 psi，最低要求 40 psi。",
    "check the manifold and the check valve for leaks", "检查总管和单向活门是否漏气", "AMM")

# ---------------- 3 燃油渗漏 · 安全处置 ----------------
add("燃油渗漏 · 安全处置", "safety", "a fuel leak at the drain mast",
    "There is a fuel leak at the drain mast.",
    "排放桅杆处有燃油渗漏。",
    "The leak rate is sixty drops per minute.",
    "渗漏率是每分钟 60 滴。",
    "defuel the tank and replace the drain valve", "把油箱放油，更换排放活门", "AMM")
add("燃油渗漏 · 安全处置", "safety", "a fuel hose leak",
    "I found a leak on the fuel hose between the tank and the engine.",
    "我发现油箱到发动机之间的燃油软管漏油。",
    "The hose is wet, and the clamp is loose.",
    "软管是湿的，卡箍松了。",
    "tighten the clamp and do a leak check", "拧紧卡箍，然后做渗漏检查", "AMM")
add("燃油渗漏 · 安全处置", "safety", "a leak in the wing tank",
    "The left wing tank leaks near the access panel.",
    "左机翼油箱在检修盖板附近漏油。",
    "The sealant is damaged, and the area is wet.",
    "密封胶损坏，周围是湿的。",
    "remove the old sealant and apply new sealant", "清除旧密封胶，重新涂密封胶", "SRM")

# ---------------- 4 排故 · BITE 测试 ----------------
add("排故 · BITE 测试", "system", "an FMC fault code",
    "The flight management computer shows a BITE fault code.",
    "飞行管理计算机显示一个 BITE 故障代码。",
    "The code is one two three, and the fault is intermittent.",
    "代码是 123，故障是间歇性的。",
    "read the fault history and replace the line replaceable unit", "读故障历史，更换航线可更换件", "FIM")
add("排故 · BITE 测试", "system", "a TCAS test failure",
    "The traffic alert system fails the BITE test.",
    "交通告警系统 BITE 测试不通过。",
    "The test stops at the antenna check.",
    "测试停在天线检查这一步。",
    "check the antenna connector and run the test again", "检查天线插头，再跑一次测试", "FIM")
add("排故 · BITE 测试", "system", "an EGPWS fault",
    "The ground proximity system shows a fault after the BITE test.",
    "近地警告系统 BITE 测试后显示故障。",
    "The warning is intermittent during the approach phase.",
    "告警在进近阶段是间歇性的。",
    "open the fault isolation manual and record the results", "打开故障隔离手册，记录结果", "FIM")

# ---------------- 5 施工 · 力矩与工具 ----------------
add("施工 · 力矩与工具", "procedure", "a wrong torque value",
    "I torqued the bolts to twenty five newton meters.",
    "我把螺栓拧到了 25 牛·米。",
    "The manual gives a value of forty newton meters.",
    "手册要求 40 牛·米。",
    "loosen the bolts and torque them again to the correct value", "松开螺栓，按正确值重新拧紧", "AMM")
add("施工 · 力矩与工具", "procedure", "a missing adapter",
    "The torque wrench does not fit this bolt.",
    "这把力矩扳手配不上这个螺栓。",
    "The bolt is one half inch, and the wrench is three eighths.",
    "螺栓是 1/2 英寸，扳手是 3/8 英寸。",
    "find the adapter and the correct wrench in the tool room", "去工具间找转接头和合适的扳手", "AMM")
add("施工 · 力矩与工具", "procedure", "an expired torque wrench",
    "The torque wrench calibration is out of date.",
    "这把力矩扳手的校准过期了。",
    "The calibration label shows last month.",
    "校准标签是上个月的。",
    "send the wrench to the tool room and use a calibrated one", "把扳手送回工具间，换一把校准合格的", "AMM")

# ---------------- 6 勤务 · 加滑油 ----------------
add("勤务 · 加滑油", "procedure", "a low oil level",
    "The engine oil level is below the minimum mark.",
    "发动机滑油量低于最低标记。",
    "The dipstick shows four quarts, and the limit is six.",
    "油尺显示 4 夸脱，最低要求 6 夸脱。",
    "add two quarts of oil and run the engine", "加两夸脱滑油，然后试车", "AMM")
add("勤务 · 加滑油", "procedure", "the wrong oil grade",
    "The oil can shows a different grade from the manual.",
    "油桶上的牌号和手册要求不一样。",
    "The manual asks for twenty weight oil.",
    "手册要求 20 号滑油。",
    "drain the oil and fill it with the correct grade", "把油放掉，加正确牌号的滑油", "AMM")
add("勤务 · 加滑油", "procedure", "an oil overfill",
    "The oil quantity is above the maximum mark.",
    "滑油量高于最高标记。",
    "The level is one quart too high.",
    "液面高出一夸脱。",
    "drain one quart of oil and do a leak check", "放掉一夸脱，再做渗漏检查", "AMM")

# ---------------- 7 驾驶舱 / 面板警告 ----------------
add("驾驶舱/面板警告", "system", "a master caution light",
    "The master caution light comes on in the cockpit.",
    "驾驶舱主警告灯亮了。",
    "The system page shows low hydraulic pressure.",
    "系统页面显示液压压力低。",
    "open the checklist and do the non-normal procedure", "打开检查单，执行非正常程序", "AMM")
add("驾驶舱/面板警告", "system", "a low fuel level warning",
    "The low fuel level warning shows on the center tank.",
    "中央油箱显示低油量警告。",
    "The tank quantity is four hundred kilograms.",
    "油箱油量是 400 公斤。",
    "check the tank quantity and the fuel pump", "检查油量和燃油泵", "AMM")
add("驾驶舱/面板警告", "system", "a cargo door warning",
    "The cargo door warning stays on after the door is closed.",
    "货舱门关上后，舱门警告灯还亮着。",
    "The sensor shows the door is not locked.",
    "传感器显示门没有锁好。",
    "open the door and lock it again by hand", "打开舱门，用手重新锁好", "AMM")

# ---------------- 8 查手册 · 不确定时 ----------------
add("查手册 · 不确定时", "document", "the AMM chapter",
    "I do not know which AMM chapter to use.",
    "我不知道该用 AMM 哪一章。",
    "The task is the replacement of the hydraulic pump.",
    "任务是更换液压泵。",
    "open chapter twenty nine and find the task", "打开第 29 章，找到这个任务", "AMM")
add("查手册 · 不确定时", "document", "the part number of a seal",
    "I need the part number of the seal.",
    "我需要这个封圈的件号。",
    "The seal is in the landing gear assembly.",
    "这个封圈在起落架组件里。",
    "open the parts catalogue and find the number", "打开零件目录，查出件号", "IPC")
add("查手册 · 不确定时", "document", "the repair method for a crack",
    "I need the repair method for a skin crack.",
    "我需要蒙皮裂纹的修理方法。",
    "The crack is in the fuselage skin between the frames.",
    "裂纹在框与框之间的机身蒙皮上。",
    "open the structural repair manual and find the repair", "打开结构修理手册，找到对应的修理", "SRM")

# ---------------- 9 工具管理 · 校准 ----------------
add("工具管理 · 校准", "tool", "a torque wrench with expired calibration",
    "The torque wrench calibration is out of date.",
    "力矩扳手的校准过期了。",
    "The label shows last month.",
    "标签是上个月的。",
    "send it to the tool room and take a calibrated wrench", "送回工具间，换一把校准过的", "AMM")
add("工具管理 · 校准", "tool", "a multimeter that reads zero",
    "The multimeter shows zero on every range.",
    "万用表在每个档位都显示零。",
    "The battery is new, so the meter is faulty.",
    "电池是新的，所以是表坏了。",
    "replace the multimeter and check the voltage again", "换一块万用表，重新测电压", "AMM")
add("工具管理 · 校准", "tool", "a pressure gauge with an offset",
    "The pressure gauge reads two bar when it is disconnected.",
    "压力表没接上时读数就是 2 bar。",
    "The needle does not return to zero.",
    "指针不回零。",
    "use a calibrated gauge and record the reading", "换一块校准过的表，记录读数", "AMM")

# ---------------- 10 结构检查 · 裂纹 ----------------
add("结构检查 · 裂纹", "structure", "a crack in the fuselage skin",
    "I found a crack in the fuselage skin.",
    "我发现机身蒙皮上有一条裂纹。",
    "The crack is twenty millimeters long near a rivet row.",
    "裂纹长 20 毫米，在铆钉排附近。",
    "stop drilling the crack and report it to engineering", "在裂纹尖端打止裂孔，并报告工程部门", "SRM")
add("结构检查 · 裂纹", "structure", "a crack in a stringer",
    "The stringer has a crack at the frame joint.",
    "长桁在框接头处有裂纹。",
    "The crack is five millimeters long.",
    "裂纹长 5 毫米。",
    "open the structural repair manual and do a temporary repair", "打开结构修理手册，做临时修理", "SRM")
add("结构检查 · 裂纹", "structure", "a crack at the radome",
    "The radome has a crack near the lightning diverter.",
    "雷达罩在放电条附近有裂纹。",
    "The crack is dry and does not go through the skin.",
    "裂纹是干的，没有穿透。",
    "record the finding and apply a protective patch", "记录缺陷，贴保护性补片", "SRM")

# ---------------- 11 勤务 · 氧气瓶 ----------------
add("勤务 · 氧气瓶", "safety", "low oxygen pressure",
    "The crew oxygen pressure is nine hundred psi.",
    "机组氧气压力是 900 psi。",
    "The minimum for dispatch is one thousand psi.",
    "放行最低要求是 1000 psi。",
    "replace the oxygen cylinder before dispatch", "放行前更换氧气瓶", "AMM")
add("勤务 · 氧气瓶", "safety", "an oxygen leak",
    "I can hear a leak at the oxygen regulator.",
    "我听到氧气调节器那里有漏气声。",
    "The pressure drops when the valve is open.",
    "打开活门时压力会下降。",
    "close the valve and replace the regulator", "关活门，更换调节器", "AMM")
add("勤务 · 氧气瓶", "safety", "a mask that does not supply oxygen",
    "The right crew mask does not supply oxygen.",
    "右侧机组氧气面罩不出氧。",
    "The flow indicator stays black when the mask is pulled.",
    "拉下面罩时流量指示器不变成绿色。",
    "replace the mask hose and test the flow", "更换面罩软管，测试流量", "AMM")

# ---------------- 12 完工 · 放行签字 ----------------
add("完工 · 放行签字", "document", "a missing signature",
    "The task card has no signature for the last step.",
    "工卡最后一步没有签字。",
    "The mechanic finished the work but forgot to sign.",
    "机务做完了，但忘了签字。",
    "sign the step and close the task card", "补签这一步，关闭工卡", "AMM")
add("完工 · 放行签字", "document", "a deferred defect",
    "The defect is deferred to the next check.",
    "这个缺陷推迟到下次定检处理。",
    "The minimum equipment list allows thirty days for this item.",
    "最低设备清单允许这个项目保留 30 天。",
    "record the deferral and get the release signature", "记录保留项目，取得放行签字", "MEL")
add("完工 · 放行签字", "document", "a changed work card revision",
    "The work card revision is not the latest one.",
    "工卡版本不是最新的。",
    "The planning department issued revision three today.",
    "计划部门今天发了第 3 版。",
    "replace the card with the new revision and do the steps again", "换用新版本工卡，重新做这些步骤", "AMM")

# ---------------- 13 功能测试 · 收放 ----------------
add("功能测试 · 收放", "procedure", "the landing gear does not retract",
    "The landing gear does not retract during the test.",
    "测试时起落架收不上。",
    "The green light stays on after the handle is up.",
    "手柄收起后绿灯还亮着。",
    "check the hydraulic lines and the uplock", "检查液压管路和上锁机构", "AMM")
add("功能测试 · 收放", "procedure", "the flap moves slowly",
    "The flap moves slowly during the test.",
    "测试时襟翼动作很慢。",
    "The retraction takes forty seconds instead of twenty.",
    "收起用了 40 秒，正常是 20 秒。",
    "measure the hydraulic flow and check the restrictor", "测量液压流量，检查限流器", "AMM")
add("功能测试 · 收放", "procedure", "the spoiler does not deploy",
    "The spoiler does not deploy during the ground test.",
    "地面测试时扰流板不放出。",
    "The pressure is normal, so the actuator is suspect.",
    "压力正常，所以怀疑作动筒。",
    "replace the spoiler actuator and test again", "更换扰流板作动筒，再测试", "AMM")

# ---------------- 14 APU · 启动失败 ----------------
add("APU · 启动失败", "system", "the APU does not start",
    "The APU does not start in the automatic mode.",
    "APU 在自动模式下启动不了。",
    "The start light goes off after ten seconds.",
    "启动灯十秒后就灭了。",
    "check the APU fuel valve and the inlet door", "检查 APU 燃油活门和进气门", "AMM")
add("APU · 启动失败", "system", "low APU oil pressure",
    "The APU oil pressure is low during the start.",
    "启动过程中 APU 滑油压力低。",
    "The pressure is fifteen psi, and the limit is thirty.",
    "压力 15 psi，最低要求 30 psi。",
    "check the oil level and the oil filter", "检查滑油量和滑油滤", "AMM")
add("APU · 启动失败", "system", "an APU control unit fault",
    "The APU electronic control unit shows a fault.",
    "APU 电子控制组件显示故障。",
    "The fault code is logged after the second start attempt.",
    "第二次启动尝试后记录了故障代码。",
    "do the BITE test and record the code", "做 BITE 测试，记录代码", "FIM")

# ---------------- 15 发动机 · 振动高 ----------------
add("发动机 · 振动高", "system", "high engine vibration",
    "The engine vibration is high at the cruise setting.",
    "巡航推力时发动机振动值偏高。",
    "The value is three point five units, and the limit is two.",
    "振动值是 3.5，限制是 2.0。",
    "check the fan for imbalance and clean the blades", "检查风扇是否不平衡，清洁叶片", "AMM")
add("发动机 · 振动高", "system", "foreign object damage",
    "I found foreign object damage on the fan blades.",
    "我发现风扇叶片有外物损伤。",
    "Three blades have small nicks at the leading edge.",
    "三片叶片前缘有小缺口。",
    "blend the nicks and record the result", "打磨缺口，记录结果", "AMM")
add("发动机 · 振动高", "system", "a bearing noise",
    "The engine makes a noise from the rear bearing.",
    "发动机后轴承处有异响。",
    "The noise is loud when the engine runs down.",
    "发动机减速时声音很大。",
    "remove the engine and send it to the shop", "拆下发动机送修", "AMM")

# ---------------- 16 冬季运行 · 除冰 ----------------
add("冬季运行 · 除冰", "safety", "the wrong deicing fluid",
    "The deicing fluid type is not correct for the weather.",
    "除冰液牌号和天气条件不匹配。",
    "The fluid is type one, and the holdover time is too short.",
    "用的是 I 型液，保持时间太短。",
    "apply type four fluid and record the time", "改用 IV 型液，记录保持时间", "AMM")
add("冬季运行 · 除冰", "safety", "snow on the wing",
    "There is snow on the upper wing before departure.",
    "起飞前上翼面有积雪。",
    "The snow layer is five millimeters thick.",
    "积雪厚 5 毫米。",
    "apply deicing fluid until the wing is clean", "喷洒除冰液直到翼面干净", "AMM")
add("冬季运行 · 除冰", "safety", "an anti-ice valve fault",
    "The wing anti-ice valve does not open.",
    "机翼防冰活门打不开。",
    "The valve light stays amber after the test.",
    "测试后活门指示灯一直橙色。",
    "check the valve and the control circuit", "检查活门和控制电路", "FIM")

# ---------------- 17 舱门 · 封严损坏 ----------------
add("舱门 · 封严损坏", "structure", "a damaged door seal",
    "The passenger door seal is damaged.",
    "客舱门封严损坏。",
    "There is a cut ten centimeters long on the lower side.",
    "下侧有一道 10 厘米长的割口。",
    "replace the seal and do a pressurization test", "更换封严，做增压测试", "AMM")
add("舱门 · 封严损坏", "structure", "a pressurization leak",
    "The cabin pressure does not hold during the test.",
    "增压测试时座舱压力保持不住。",
    "The pressure drops one psi per minute.",
    "压力每分钟下降 1 psi。",
    "do a leak check around the doors and the windows", "对舱门和窗户周围做渗漏检查", "AMM")
add("舱门 · 封严损坏", "structure", "a cargo door that does not lock",
    "The forward cargo door does not lock in the closed position.",
    "前货舱门关到位后锁不上。",
    "The handle moves, but the lock pin does not engage.",
    "手柄能动，但锁销进不去。",
    "adjust the lock and test the door", "调整锁机构，测试舱门", "AMM")

# ---------------- 18 电源 · 电瓶充电 ----------------
add("电源 · 电瓶充电", "system", "a battery with low charge",
    "The main battery voltage is twenty three volts.",
    "主电瓶电压只有 23 伏。",
    "The minimum for a good charge is twenty four volts.",
    "满电最低要求 24 伏。",
    "charge the battery and check the voltage again", "给电瓶充电，再测电压", "AMM")
add("电源 · 电瓶充电", "system", "a battery charger fault",
    "The battery charger shows a fault during the charge.",
    "充电时充电机报故障。",
    "The current stays at zero after two hours.",
    "两小时后电流还是零。",
    "replace the charger and start the charge again", "更换充电机，重新充电", "AMM")
add("电源 · 电瓶充电", "system", "a hot battery",
    "The battery is hot after the charge.",
    "充电后电瓶发烫。",
    "The temperature is fifty degrees, and the limit is forty five.",
    "温度 50 度，限制是 45 度。",
    "stop the charge and cool the battery before the test", "停止充电，等电瓶冷却后再测试", "AMM")

# ---------------- 19 机轮 · 刹车磨损 ----------------
add("机轮 · 刹车磨损", "procedure", "a worn brake",
    "The brake wear pin is not visible.",
    "刹车磨损指示销已经看不到。",
    "The brake is worn to the limit.",
    "刹车已经磨到极限。",
    "replace the brake unit and do a brake test", "更换刹车组件，做刹车测试", "AMM")
add("机轮 · 刹车磨损", "procedure", "a brake temperature warning",
    "The brake temperature warning comes on after landing.",
    "落地后刹车温度警告灯亮。",
    "The temperature is five hundred degrees, and the limit is four hundred.",
    "温度 500 度，限制是 400 度。",
    "let the brake cool and check the fan", "让刹车冷却，检查散热风扇", "AMM")
add("机轮 · 刹车磨损", "procedure", "an anti-skid fault",
    "The anti-skid system shows a fault.",
    "防滞系统显示故障。",
    "The test fails on the left wheel speed sensor.",
    "测试在左轮速传感器这一步失败。",
    "replace the sensor and do the anti-skid test", "更换传感器，做防滞测试", "FIM")

# ---------------- 20 勤务 · 轮胎气压 ----------------
add("勤务 · 轮胎气压", "procedure", "low tire pressure",
    "The left main tire pressure is one hundred and seventy psi.",
    "左主轮胎压力是 170 psi。",
    "The nominal value is two hundred psi.",
    "标准值是 200 psi。",
    "inflate the tire and check for a leak", "给轮胎充气，然后查漏", "AMM")
add("勤务 · 轮胎气压", "procedure", "a leaking tire valve",
    "The tire valve leaks when I put soap water on it.",
    "涂肥皂水时轮胎气门嘴漏气。",
    "Bubbles appear around the valve core.",
    "气门芯周围冒泡。",
    "replace the valve core and do a leak check", "更换气门芯，做渗漏检查", "AMM")
add("勤务 · 轮胎气压", "procedure", "a gauge with a wrong reading",
    "The gauge shows a different pressure from the panel value.",
    "压力表读数和面板显示值不一致。",
    "The two gauges differ by thirty psi.",
    "两块表相差 30 psi。",
    "use a calibrated gauge and compare again", "换校准过的表，重新比对", "AMM")

# ---------------- 21 大气数据 · 空速管 ----------------
add("大气数据 · 空速管", "system", "a blocked pitot tube",
    "The airspeed does not change after the pitot cover is removed.",
    "取下空速管套后，空速指示没有变化。",
    "The heater is on, but the airspeed stays at zero.",
    "加温已开，空速仍然指零。",
    "remove the pitot tube and check the passage", "拆下空速管，检查管路是否通畅", "AMM")
add("大气数据 · 空速管", "system", "a pitot heater fault",
    "The pitot heater does not get warm.",
    "空速管加温不热。",
    "The current is zero when the heater is switched on.",
    "打开加温时电流是零。",
    "check the circuit breaker and the heater element", "检查断路器、加热元件", "FIM")
add("大气数据 · 空速管", "system", "a blocked static port",
    "The altimeter does not change when the static port is tested.",
    "测试时高度表随静压孔没有变化。",
    "The pressure stays the same during the test.",
    "测试过程中压力保持不变。",
    "clean the static port and do a leak test", "清洁静压孔，做气密测试", "AMM")

# ---------------- 22 电气 · 灯光故障 ----------------
add("电气 · 灯光故障", "system", "a landing light that does not come on",
    "The left landing light does not come on.",
    "左着陆灯不亮。",
    "The voltage at the connector is twenty eight volts.",
    "插头处电压是 28 伏。",
    "replace the lamp unit and test the light", "更换灯组件，测试灯光", "AMM")
add("电气 · 灯光故障", "system", "a cabin light that flickers",
    "The cabin light in row twelve flickers.",
    "12 排的客舱灯闪烁。",
    "The flicker stops when the panel is touched.",
    "一碰面板就不闪。",
    "check the connector and tighten the screws", "检查插头，拧紧螺钉", "AMM")
add("电气 · 灯光故障", "system", "a strobe light failure",
    "The right wing strobe light does not flash.",
    "右翼频闪灯不闪。",
    "The power unit clicks, but there is no flash.",
    "电源组件有咔哒声，但不闪光。",
    "replace the strobe power unit and test", "更换频闪电源组件，测试", "AMM")

# ---------------- 23 客舱 · 厨房设备 (2) ----------------
add("客舱 · 厨房设备", "system", "an oven that does not heat",
    "The forward galley oven does not heat.",
    "前厨房烤箱不加热。",
    "The light is on, but the temperature stays low.",
    "灯亮，但温度上不去。",
    "check the power supply and replace the oven", "检查供电，更换烤箱", "AMM")
add("客舱 · 厨房设备", "system", "a coffee maker leak",
    "The galley coffee maker leaks water.",
    "厨房咖啡机漏水。",
    "The water comes from the lower connection.",
    "水从下部接头处漏出。",
    "tighten the connection and test the unit", "拧紧接头，测试设备", "AMM")

# ---------------- 24 货运 · 装载检查 ----------------
add("货运 · 装载检查", "procedure", "a loose cargo net",
    "The cargo net is not tight on the pallet.",
    "货板上的货网没有拉紧。",
    "The net can move ten centimeters.",
    "货网能晃动 10 厘米。",
    "tighten the net and check the locks", "拉紧货网，检查锁扣", "AMM")
add("货运 · 装载检查", "procedure", "an overweight load",
    "The load is heavier than the load sheet.",
    "实际重量比装机单上的重。",
    "The scale shows one hundred kilograms more.",
    "秤上多出 100 公斤。",
    "remove the extra load and make a new load sheet", "卸下多出的货物，重做装机单", "AMM")
add("货运 · 装载检查", "procedure", "damaged dangerous goods",
    "A dangerous goods package is damaged.",
    "一件危险品包装破损。",
    "The outer package has a tear, and the label is missing.",
    "外包装有裂口，标签也丢了。",
    "remove the package and tell load control", "把包装卸下，通知载重部门", "AMM")

# ---------------- 25 勤务 · 加油 ----------------
add("勤务 · 加油", "safety", "a missing ground connection",
    "The ground cable is not connected to the aircraft.",
    "搭地线没有接到飞机上。",
    "The fuel truck is already at the wing.",
    "加油车已经停到机翼下面了。",
    "connect the ground cable before you open the cap", "打开油箱盖之前先接好搭地线", "AMM")
add("勤务 · 加油", "safety", "a wrong fuel quantity",
    "The fuel quantity is five hundred kilograms less than ordered.",
    "油量比要求的少 500 公斤。",
    "The totalizer shows the same value.",
    "流量计显示同样的数值。",
    "add the missing fuel and record the quantity", "补加缺少的燃油，记录油量", "AMM")
add("勤务 · 加油", "safety", "a wrong fuel type",
    "The fuel truck has the wrong fuel type.",
    "加油车装的燃油牌号不对。",
    "The truck is jet A, and the aircraft needs jet A one.",
    "车上装的是 Jet A，飞机要 Jet A-1。",
    "stop the fueling and send the truck back", "停止加油，把车退回去", "AMM")

# ---------------- 26 液压 · 油液污染 ----------------
add("液压 · 油液污染", "system", "a dirty hydraulic sample",
    "The hydraulic sample is dirty.",
    "液压油取样样品很脏。",
    "There are particles on the filter patch.",
    "滤纸上能看到颗粒。",
    "take a new sample and send it to the lab", "重新取样，送实验室化验", "AMM")
add("液压 · 油液污染", "system", "a clogged hydraulic filter",
    "The hydraulic filter bypass light is on.",
    "液压滤旁通灯亮了。",
    "The filter differential pressure is high.",
    "滤子压差过高。",
    "replace the filter element and test the system", "更换滤芯，测试系统", "AMM")
add("液压 · 油液污染", "system", "a low hydraulic reservoir level",
    "The hydraulic reservoir level is low.",
    "液压油箱液位低。",
    "The sight glass shows the level below the minimum.",
    "观察窗显示液面低于最低线。",
    "find the leak and fill the reservoir", "查找渗漏点，补充液压油", "AMM")

# ---------------- 27 发动机 · 滑油消耗 (2) ----------------
add("发动机 · 滑油消耗", "system", "high oil consumption",
    "The engine oil consumption is high.",
    "发动机滑油消耗偏高。",
    "The engine uses one quart per hour.",
    "每小时消耗一夸脱。",
    "check the oil lines and the seals for leaks", "检查滑油管路和封严是否渗漏", "AMM")
add("发动机 · 滑油消耗", "system", "an oil leak at the drain",
    "There is oil at the engine drain mast.",
    "发动机排放桅杆处有油。",
    "The oil is clean, and the leak is small.",
    "油是干净的，渗漏量很小。",
    "clean the area and run the engine to find the leak", "清理干净，试车找渗漏点", "AMM")

# ---------------- 28 发动机 · 风扇叶片 ----------------
add("发动机 · 风扇叶片", "structure", "small nicks on the fan blades",
    "I found small nicks on the fan blades.",
    "我发现风扇叶片上有小缺口。",
    "The nicks are one millimeter deep.",
    "缺口深 1 毫米。",
    "blend the nicks and record the result", "打磨缺口，记录结果", "AMM")
add("发动机 · 风扇叶片", "structure", "damage on the fan leading edge",
    "The fan leading edge has a dent.",
    "风扇前缘有一处凹坑。",
    "The dent is four millimeters wide.",
    "凹坑宽 4 毫米。",
    "replace the blade and check the balance", "更换叶片，检查平衡", "AMM")
add("发动机 · 风扇叶片", "structure", "a loose fan blade",
    "One fan blade feels loose in the root.",
    "有一片风扇叶片在根部感觉松动。",
    "There is movement when the blade is moved by hand.",
    "用手晃动叶片时有间隙。",
    "remove the blade and inspect the root", "拆下叶片，检查叶根", "AMM")

# ---------------- 29 结构 · 雷击检查 (2) ----------------
add("结构 · 雷击检查", "structure", "a lightning strike",
    "I found a lightning strike on the radome.",
    "我发现雷达罩上有雷击点。",
    "The entry point is a small hole.",
    "入点是—个小孔。",
    "inspect the area and record the damage", "检查周围区域，记录损伤", "SRM")
add("结构 · 雷击检查", "structure", "damaged bonding straps",
    "The bonding straps near the strike are damaged.",
    "雷击点附近的搭接带损坏。",
    "Two straps are burned.",
    "两根搭接带烧蚀。",
    "replace the straps and do a bonding test", "更换搭接带，做搭接电阻测试", "SRM")

# ---------------- 30 结构 · 鸟击检查 ----------------
add("结构 · 鸟击检查", "structure", "a bird strike on the radome",
    "I found a bird strike on the radome.",
    "我发现雷达罩上有鸟击痕迹。",
    "There is a mark, and the paint is cracked.",
    "有一处痕迹，漆层开裂。",
    "inspect the radome and record the damage", "检查雷达罩，记录损伤", "SRM")
add("结构 · 鸟击检查", "structure", "a bird strike on the leading edge",
    "The wing leading edge has a bird strike mark.",
    "机翼前缘有鸟击痕迹。",
    "The mark is twenty centimeters wide.",
    "痕迹宽 20 厘米。",
    "check the slat and the skin for cracks", "检查缝翼和蒙皮是否有裂纹", "SRM")
add("结构 · 鸟击检查", "structure", "a bird strike on the engine",
    "The engine inlet has bird remains.",
    "发动机进气道里有鸟类残留物。",
    "The fan blades are dirty but not damaged.",
    "风扇叶片脏了，但没有损伤。",
    "clean the inlet and check the blades", "清洁进气道，检查叶片", "AMM")

# ---------------- 31 起落架 · 减震支柱勤务 ----------------
add("起落架 · 减震支柱勤务", "procedure", "low shock strut pressure",
    "The right main shock strut pressure is low.",
    "右主减震支柱压力低。",
    "The gauge shows eighty psi, and the limit is one hundred.",
    "表压 80 psi，要求 100 psi。",
    "service the strut with nitrogen", "用氮气给支柱充气", "AMM")
add("起落架 · 减震支柱勤务", "procedure", "a leaking strut seal",
    "The shock strut leaks oil at the seal.",
    "减震支柱封严处漏油。",
    "There is oil on the chrome surface.",
    "镀铬面上有油迹。",
    "replace the seal and service the strut", "更换封严，给支柱勤务", "AMM")
add("起落架 · 减震支柱勤务", "procedure", "a strut that is too stiff",
    "The nose strut is too stiff during the taxi test.",
    "滑行测试时前起落架支柱太硬。",
    "The strut does not move when the nose is pushed.",
    "压机头时支柱不动。",
    "check the oil level and the charge pressure", "检查油量和充气压力", "AMM")

# ---------------- 32 安全 · 顶升作业 ----------------
add("安全 · 顶升作业", "safety", "a wrong jack point",
    "The jack is not under the correct point.",
    "千斤顶没有顶在规定的顶升点上。",
    "The manual gives a different jacking point.",
    "手册规定的顶升点在别处。",
    "lower the aircraft and move the jack", "放下飞机，移动千斤顶", "AMM")
add("安全 · 顶升作业", "safety", "a missing safety lock",
    "The safety lock is not installed on the jack.",
    "千斤顶上的保险锁没有装。",
    "The aircraft is already lifted.",
    "飞机已经顶起来了。",
    "install the safety lock before you work under the aircraft", "钻到机腹工作前先装好保险锁", "AMM")
add("安全 · 顶升作业", "safety", "too much load on one jack",
    "One jack carries more load than the others.",
    "一个千斤顶承受的载荷比其他大。",
    "The gauge shows more than the limit.",
    "表压超过限制值。",
    "adjust the jacks and check the level", "调整千斤顶，检查水平", "AMM")

# ---------------- 33 驾驶舱 · 火警测试 (2) ----------------
add("驾驶舱 · 火警测试", "safety", "a fire loop fault",
    "The engine fire loop test fails.",
    "发动机火警环路测试不通过。",
    "The test shows an open loop on the left side.",
    "测试显示左侧环路开路。",
    "check the loop connector and test again", "检查环路插头，再测试", "FIM")
add("驾驶舱 · 火警测试", "safety", "a fire extinguisher fault",
    "The fire extinguisher squib shows a fault.",
    "灭火瓶引爆管显示故障。",
    "The test light stays off.",
    "测试灯不亮。",
    "replace the squib and repeat the test", "更换引爆管，重做测试", "AMM")

# ---------------- 34 客舱 · 应急设备 ----------------
add("客舱 · 应急设备", "safety", "an expired escape slide",
    "The escape slide is out of date.",
    "应急滑梯超过有效期。",
    "The date on the pack is last month.",
    "包装上的日期是上个月。",
    "replace the slide and record the date", "更换滑梯，记录日期", "AMM")
add("客舱 · 应急设备", "safety", "a missing life vest",
    "One life vest is missing in row twenty.",
    "20 排少了一件救生衣。",
    "The seat pocket is empty.",
    "座椅口袋是空的。",
    "install a new life vest and check the record", "补装救生衣，核对记录", "AMM")
add("客舱 · 应急设备", "safety", "an ELT that does not test",
    "The emergency locator transmitter does not pass the self test.",
    "应急定位发射机自检不通过。",
    "The test light does not flash.",
    "测试灯不闪。",
    "replace the battery and test the transmitter", "更换电池，测试发射机", "AMM")

# ---------------- 35 交接班 · 工作状态 (2) ----------------
add("交接班 · 工作状态", "document", "an open work item",
    "One work item is still open from the last shift.",
    "上一班还有一个工作项目没完成。",
    "The task card is not signed.",
    "工卡还没有签字。",
    "finish the task and sign the card", "完成工作并签署工卡", "AMM")
add("交接班 · 工作状态", "document", "a tool not returned",
    "One tool is missing from the tool box.",
    "工具箱里少了一件工具。",
    "The tool is a torque wrench.",
    "少的是一把力矩扳手。",
    "find the tool and record it in the log", "找回工具，登记在工具记录本上", "AMM")

# ---------------- 36 记录 · 工卡签署 (2) ----------------
add("记录 · 工卡签署", "document", "an unsigned step",
    "The last step of the task card is not signed.",
    "工卡最后一步没有签。",
    "The work is complete, but the box is empty.",
    "工作做完了，签字栏是空的。",
    "sign the step and return the card", "签字后把工卡交回", "AMM")
add("记录 · 工卡签署", "document", "a wrong card revision",
    "The task card has an old revision number.",
    "工卡版本号是旧的。",
    "Planning has a new revision.",
    "计划部门有新版本。",
    "get the new card and repeat the steps", "领取新工卡，重新做这些步骤", "AMM")

# ---------------- 37 地面 · 牵引作业 (2) ----------------
add("地面 · 牵引作业", "safety", "a tow bar that is not connected",
    "The tow bar is not locked on the nose gear.",
    "拖车杆没有锁在前起落架上。",
    "The lock pin does not go in.",
    "锁定销插不进去。",
    "stop the towing and connect the tow bar again", "停止牵引，重新连接拖车杆", "AMM")
add("地面 · 牵引作业", "safety", "no wing walker",
    "There is no wing walker during the tow.",
    "牵引时没有翼尖监护员。",
    "The wing tip is close to the hangar door.",
    "翼尖离机库门很近。",
    "stop the tow and wait for the wing walker", "停止牵引，等监护员到位", "AMM")

# ---------------- 38 地面 · 外部电源 (2) ----------------
add("地面 · 外部电源", "system", "a low ground power voltage",
    "The ground power voltage is one hundred and ten volts.",
    "地面电源电压只有 110 伏。",
    "The aircraft needs one hundred and fifteen volts.",
    "飞机需要 115 伏。",
    "check the cable and the ground power unit", "检查电缆和地面电源车", "AMM")
add("地面 · 外部电源", "system", "a damaged power cable",
    "The ground power cable has damaged insulation.",
    "地面电源电缆绝缘层破损。",
    "The copper is visible near the plug.",
    "插头附近能看到铜丝。",
    "replace the cable before you connect it", "连接之前先换电缆", "AMM")

# ---------------- 39 空调 · 组件故障 ----------------
add("空调 · 组件故障", "system", "a pack fault",
    "The air conditioning pack shows a fault.",
    "空调组件显示故障。",
    "The pack outlet temperature is high.",
    "组件出口温度过高。",
    "check the pack valve and the sensor", "检查组件活门和传感器", "FIM")
add("空调 · 组件故障", "system", "a cabin temperature that is too high",
    "The cabin temperature is thirty degrees.",
    "客舱温度 30 度。",
    "The selected temperature is twenty two.",
    "设定温度是 22 度。",
    "check the pack controller and the trim valve", "检查组件控制器和配平活门", "AMM")
add("空调 · 组件故障", "system", "a pack valve that does not open",
    "The pack valve does not open after the switch is on.",
    "开关打开后组件活门不开。",
    "There is no airflow from the pack.",
    "组件没有气流出来。",
    "replace the valve and test the pack", "更换活门，测试组件", "AMM")

# ---------------- 40 防冰 · 活门故障 (2) ----------------
add("防冰 · 活门故障", "system", "an anti-ice valve fault",
    "The wing anti-ice valve does not open.",
    "机翼防冰活门打不开。",
    "The valve light stays amber.",
    "活门指示灯一直橙色。",
    "check the valve connector and test again", "检查活门插头，再测试", "FIM")
add("防冰 · 活门故障", "system", "a cowl anti-ice leak",
    "The engine cowl anti-ice duct leaks.",
    "发动机整流罩防冰管路漏气。",
    "Hot air comes out near the clamp.",
    "卡箍附近漏热空气。",
    "tighten the clamp and test the system", "拧紧卡箍，测试系统", "AMM")


# ---------------- 生成 ----------------
def U(s):
    return s[:1].upper() + s[1:]


PATTERNS = [
    # 0
    dict(
        lines=[
            ("A", lambda r: U(r['prob'])),
            ("B", lambda r: "How bad is it?"),
            ("A", lambda r: U(r['det'])),
            ("B", lambda r: "OK. Then " + r['act'] + "."),
            ("A", lambda r: "Which document do I use?"),
            ("B", lambda r: "Open the " + r['doc'] + "."),
        ],
        zh=[
            ("A", lambda r: r['probz']),
            ("B", lambda r: "有多严重？"),
            ("A", lambda r: r['detz']),
            ("B", lambda r: "好，那就" + r['actz'] + "。"),
            ("A", lambda r: "我用哪份手册？"),
            ("B", lambda r: "打开 " + r['doc'] + "。"),
        ],
        q1=("What is the problem?", "问题是什么？"),
        q2=("What will the mechanic do?", "机务接下来做什么？"),
        q3=("Which document is used?", "用哪份手册？"),
    ),
    # 1
    dict(
        lines=[
            ("A", lambda r: "I have to report this: " + r['prob']),
            ("B", lambda r: "Give me the details."),
            ("A", lambda r: U(r['det'])),
            ("B", lambda r: "Understood. " + U(r['act']) + "."),
            ("A", lambda r: "Should I write it in the log?"),
            ("B", lambda r: "Yes. And check the " + r['doc'] + "."),
        ],
        zh=[
            ("A", lambda r: "我要报告一下：" + r['probz']),
            ("B", lambda r: "说详细情况。"),
            ("A", lambda r: r['detz']),
            ("B", lambda r: "明白，" + r['actz'] + "。"),
            ("A", lambda r: "要写进记录本吗？"),
            ("B", lambda r: "要，再查一下 " + r['doc'] + "。"),
        ],
        q1=("What did the mechanic find?", "机务发现了什么？"),
        q2=("What is the next action?", "下一步做什么？"),
        q3=("Which document is mentioned?", "提到哪份手册？"),
    ),
    # 2
    dict(
        lines=[
            ("A", lambda r: U(r['prob']) + " What do you think?"),
            ("B", lambda r: "Check it again and tell me the value."),
            ("A", lambda r: U(r['det'])),
            ("B", lambda r: "Good. " + U(r['act']) + "."),
            ("A", lambda r: "Do you want the reference?"),
            ("B", lambda r: "Yes. Use the " + r['doc'] + "."),
        ],
        zh=[
            ("A", lambda r: r['probz'] + "你觉得呢？"),
            ("B", lambda r: "再确认一下，把数值告诉我。"),
            ("A", lambda r: r['detz']),
            ("B", lambda r: "好，" + r['actz'] + "。"),
            ("A", lambda r: "要查手册吗？"),
            ("B", lambda r: "要，用 " + r['doc'] + "。"),
        ],
        q1=("What is reported?", "报告的是什么问题？"),
        q2=("What does the supervisor ask the mechanic to do?", "主管让机务做什么？"),
        q3=("Where is the reference?", "参考资料在哪份手册？"),
    ),
]


def build():
    items = []
    n = len(R)
    for i, row in enumerate(R):
        pat = PATTERNS[i % len(PATTERNS)]
        lines = [dict(sp=sp, t=f(row)) for sp, f in pat['lines']]
        lines_zh = [f(row) for sp, f in pat['zh']]
        script = " ".join("%s: %s" % (ln['sp'], ln['t']) for ln in lines)
        zh = "\n".join("%s：%s" % (ln['sp'], z) for ln, z in zip(lines, lines_zh))

        # 干扰项：取同 topic 的其他行的 key / act / doc
        same = [r for j, r in enumerate(R) if j != i and r['topic'] == row['topic']]
        pool = same if len(same) >= 2 else [r for j, r in enumerate(R) if j != i]
        k1, k2 = pool[i % len(pool)], pool[(i + 5) % len(pool)]
        a1, a2 = pool[(i + 2) % len(pool)], pool[(i + 7) % len(pool)]
        docs = [d for d in ("AMM", "FIM", "SRM", "IPC", "MEL") if d != row['doc']]
        d1, d2 = docs[i % len(docs)], docs[(i + 1) % len(docs)]

        qs = []
        for stem, zhq, correct, wrong in (
            (pat['q1'][0], pat['q1'][1], row['key'], (k1['key'], k2['key'])),
            (pat['q2'][0], pat['q2'][1], row['act'], (a1['act'], a2['act'])),
            (pat['q3'][0], pat['q3'][1], row['doc'], (d1, d2)),
        ):
            opts = [correct, wrong[0], wrong[1]]
            ans = i % 3
            # 让正确项落在 ans 位置
            opts[0], opts[ans] = opts[ans], opts[0]
            seen, out = set(), []
            for o in opts:
                if o in seen:
                    o = o + " "
                seen.add(o); out.append(o)
            qs.append(dict(q=stem, opts=out, ans=ans, zhq=zhq))

        items.append(dict(
            id=1001 + i, kind="dialog", topic=row['topic'], scene=row['scene'],
            lines=lines, script=script, zh=zh, qs=qs,
            audio="audio/D%03d.mp3" % (i + 1),
        ))
    return items


if __name__ == "__main__":
    items = build()
    out = os.path.join(BASE, "listening_dialogues.json")
    io.open(out, "w", encoding="utf-8").write(json.dumps(items, ensure_ascii=False, indent=1))
    from collections import Counter
    print("scenarios:", len(items), "questions:", sum(len(x['qs']) for x in items))
    print("topics:", dict(Counter(x['topic'] for x in items)))
    print("scenes:", len(set(x['scene'] for x in items)))
    print("avg lines:", round(sum(len(x['lines']) for x in items) / len(items), 2))

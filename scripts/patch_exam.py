# -*- coding: utf-8 -*-
"""给 quiz_template.html 加「模考模式」：
   阅读 60 题（60 分钟，英译英略加量）+ 听力 25 段（30 分钟），交卷按官方规则定 1-4 级。
   改动点：CSS、blankState/ensureState、parentView、renderHome 加卡、末尾插入模考 JS。
"""
import io, sys

P = r"D:\DeepSeek\caucm9\quiz_template.html"
s = io.open(P, encoding="utf-8").read()
orig_len = len(s)

def rep(old, new, tag):
    global s
    if old not in s:
        print("MISS:", tag)
        sys.exit(1)
    s = s.replace(old, new, 1)
    print("ok:", tag)

# ---------------- 1) CSS ----------------
CSS = r"""
/* ---------------- 模考模式 ---------------- */
.exbar{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:2px 0 14px;
  padding:10px 14px;border:1px solid var(--line);border-radius:14px;background:var(--card);font-size:13px;color:var(--dim)}
.exbar b{color:var(--fg,#e8eaed);font-weight:600}
.extime{font-variant-numeric:tabular-nums;font-weight:700;font-size:19px;color:#8fb6ff;letter-spacing:.5px}
.extime.warn{color:#ffbf6b}
.extime.crit{color:#ff8a8a}
.opt.sel{border-color:#2f6fd0;background:rgba(47,111,208,.18)}
.opt.sel .k{background:#2f6fd0;border-color:#2f6fd0;color:#fff}
.exlv{font-size:64px;font-weight:800;line-height:1.05;letter-spacing:1px}
.exlv small{font-size:20px;font-weight:600;color:var(--dim);letter-spacing:0}
.exhead{text-align:center;margin:6px 0 18px}
.exbox{border:1px solid var(--line);border-radius:16px;background:var(--card);padding:16px;margin-bottom:12px}
.exbox h3{margin:0 0 10px;font-size:15px;font-weight:600}
.exrow{display:flex;justify-content:space-between;gap:10px;font-size:14px;padding:6px 0;border-bottom:1px dashed rgba(255,255,255,.06)}
.exrow:last-child{border-bottom:none}
.exrow b{font-variant-numeric:tabular-nums}
.exrule{font-size:12px;color:var(--dim);line-height:1.8}
.exrule .hit{color:#5fd08a;font-weight:700}
details.exq{border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin:8px 0;background:var(--card2,rgba(255,255,255,.03))}
details.exq summary{cursor:pointer;font-size:14px;color:var(--fg,#e8eaed)}
details.exq .bd{margin-top:10px;font-size:13px;line-height:1.7;color:var(--muted,#9aa4b2)}
details.exq .bd .q{color:var(--fg,#e8eaed);margin-bottom:6px}
details.exq .bd .a{color:#5fd08a}
details.exq .bd .b{color:#ff8a8a}
"""
rep("</style>", CSS + "</style>", "css")

# ---------------- 2) blankState ----------------
rep(
  "          lres:{}, lpick:{}, lfav:{}, lpos:0, lrandCur:null, lrandHist:[], lslow:false};",
  "          lres:{}, lpick:{}, lfav:{}, lpos:0, lrandCur:null, lrandHist:[], lslow:false,\n          exam:null};",
  "blankState")

# ---------------- 3) ensureState ----------------
rep(
  "  if(typeof s.lpos !== 'number') s.lpos = 0;\n  return s;",
  """  if(typeof s.lpos !== 'number') s.lpos = 0;
  if(!s.exam || typeof s.exam !== 'object') s.exam = null;
  if(s.exam){
    if(!Array.isArray(s.exam.paper)) s.exam.paper = [];
    if(!Array.isArray(s.exam.li)) s.exam.li = [];
    if(!s.exam.rAns || typeof s.exam.rAns !== 'object') s.exam.rAns = {};
    if(!s.exam.lAns || typeof s.exam.lAns !== 'object') s.exam.lAns = {};
    if(typeof s.exam.idx !== 'number') s.exam.idx = 0;
    if(!s.exam.stage) s.exam.stage = 'read';
    if(typeof s.exam.rDeadline !== 'number') s.exam.rDeadline = 0;
    if(typeof s.exam.lDeadline !== 'number') s.exam.lDeadline = 0;
  }
  return s;""",
  "ensureState")

# ---------------- 4) parentView ----------------
rep(
  "  if(view==='quiz' || view==='vocab'){ (curSect==='w') ? renderWMenu() : renderQMenu(); return; }",
  "  if(view==='exam'){ renderExamMenu(); return; }\n  if(view==='quiz' || view==='vocab'){ (curSect==='w') ? renderWMenu() : renderQMenu(); return; }",
  "parentView")

# ---------------- 5) 首页加卡 ----------------
rep(
  """    <button class="homecard" id="goL">
      <span class="ic">🎧</span>
      <span class="t">听力练习<small>共 ${LN} 段维修英语听力，神经语音朗读，可重复听</small></span>
      <span class="r">${lStats().done}/${LN}</span>
    </button>""",
  """    <button class="homecard" id="goL">
      <span class="ic">🎧</span>
      <span class="t">听力练习<small>共 ${LN} 段维修英语听力，神经语音朗读，可重复听</small></span>
      <span class="r">${lStats().done}/${LN}</span>
    </button>
    <button class="homecard" id="goX">
      <span class="ic">🎓</span>
      <span class="t">模考模式<small>阅读 60 题 60 分钟 + 听力 25 段 30 分钟，交卷定级</small></span>
      <span class="r">${examCardRight()}</span>
    </button>""",
  "home card")

rep(
  "  $('#goL').addEventListener('click', ()=> renderLMenu());",
  "  $('#goL').addEventListener('click', ()=> renderLMenu());\n  $('#goX').addEventListener('click', ()=> renderExamMenu());",
  "home listener")

# ---------------- 6) 模考 JS ----------------
JS = r"""
/* ================= 模考模式 ================= */
const EXAM_R = 60;          // 阅读题量
const EXAM_L = 25;          // 听力段数
const EXAM_R_MIN = 60;      // 阅读时长（分钟）
const EXAM_L_MIN = 30;      // 听力时长（分钟）
/* 官方真题比例为 英译汉 48.7% / 汉译英 31% / 英译英 20.3%（1714/1091/715），
   模考把英译英略微提量到 30%，阅读 60 题 → 26 / 16 / 18 */
const EXAM_MIX = {e2c:26, c2e:16, e2e:18};
let examTimer = null;

function examBlank(){
  return {paper:[], li:[], rAns:{}, lAns:{}, idx:0, stage:'read',
          rDeadline:0, lDeadline:0, rUsed:0, lUsed:0, result:null, createdAt:0};
}
function examNormalize(){
  if(!st.exam || typeof st.exam !== 'object'){ st.exam = null; return null; }
  const e = st.exam;
  const d = examBlank();
  for(const k in d){ if(e[k] === undefined || e[k] === null) e[k] = d[k]; }
  if(!Array.isArray(e.paper)) e.paper = [];
  if(!Array.isArray(e.li)) e.li = [];
  if(!e.rAns || typeof e.rAns !== 'object') e.rAns = {};
  if(!e.lAns || typeof e.lAns !== 'object') e.lAns = {};
  return e;
}
function examLive(){
  const e = examNormalize();
  return !!(e && e.stage !== 'done' && (e.paper.length || e.li.length));
}
function examCardRight(){
  if(examLive()) return '继续';
  if(st.exam && st.exam.result){ return 'Lv.' + st.exam.result.level; }
  return '未开始';
}
function examShuffle(a){
  for(let i=a.length-1;i>0;i--){ const j=Math.floor(Math.random()*(i+1)); const t=a[i]; a[i]=a[j]; a[j]=t; }
  return a;
}
function examBuild(){
  const e = examBlank();
  e.createdAt = Date.now();
  const pools = {e2c: examShuffle(qPoolByCat('e2c')), c2e: examShuffle(qPoolByCat('c2e')), e2e: examShuffle(qPoolByCat('e2e'))};
  let paper = [];
  for(const c in EXAM_MIX){
    const arr = pools[c] || [];
    for(let i=0;i<EXAM_MIX[c] && i<arr.length;i++) paper.push(arr[i]);
  }
  if(paper.length < EXAM_R){
    const used = {};
    paper.forEach(n=>{ used[n] = 1; });
    const rest = [];
    for(let n=1;n<=TOTAL;n++){ if(!used[n] && !st.cut[n]) rest.push(n); }
    examShuffle(rest);
    for(let i=0;paper.length<EXAM_R && i<rest.length;i++) paper.push(rest[i]);
  }
  examShuffle(paper);
  e.paper = paper.slice(0, EXAM_R);
  const lids = examShuffle(LISTEN.map(x=>x.id));
  e.li = lids.slice(0, Math.min(EXAM_L, lids.length));
  e.rDeadline = Date.now() + EXAM_R_MIN*60*1000;
  e.stage = 'read'; e.idx = 0;
  st.exam = e; save();
  return e;
}
function examLevel(rs, ls){
  if(rs >= 85 && ls >= 75) return 4;
  if(rs >= 85) return 3;
  if(rs >= 60) return 2;
  return 1;
}
const EXAM_LV_DESC = {
  4: '4 级：阅读 85 分以上且听力 75 分以上，可直接阅读并使用英文维修手册',
  3: '3 级：阅读 85 分以上、听力不足 75 分',
  2: '2 级：阅读 60–84 分',
  1: '1 级：阅读 60 分以下'
};
function examLeft(e){
  if(!e) return 0;
  if(e.stage === 'read') return Math.max(0, Math.round((e.rDeadline - Date.now())/1000));
  if(e.stage === 'listen') return Math.max(0, Math.round((e.lDeadline - Date.now())/1000));
  return 0;
}
function fmtTime(sec){
  const m = Math.floor(sec/60), s = sec%60;
  return (m<10?'0':'') + m + ':' + (s<10?'0':'') + s;
}
function examStopTimer(){ if(examTimer){ clearInterval(examTimer); examTimer = null; } }
function examStartTimer(){
  examStopTimer();
  examTimer = setInterval(()=>{
    if(view !== 'exam'){ examStopTimer(); return; }
    const e = examNormalize(); if(!e) return;
    const left = examLeft(e);
    const el = document.getElementById('exTime');
    if(el){
      el.textContent = fmtTime(left);
      el.classList.toggle('crit', left <= 60);
      el.classList.toggle('warn', left <= 300 && left > 60);
    }
    if(left <= 0){
      examStopTimer();
      if(e.stage === 'read') examToListening(true);
      else if(e.stage === 'listen') examGrade(true);
    }
  }, 500);
}

/* ---- 模考首页 ---- */
function renderExamMenu(){
  view = 'exmenu'; curSect = 'x';
  examStopTimer(); stopSpeak();
  pushView();
  const e = examNormalize();
  const live = examLive();
  const last = (st.exam && st.exam.result) ? st.exam.result : null;
  $('#back').style.display = '';
  $('#back').onclick = ()=> goUp();
  $('#title').textContent = '模考模式';
  $('#hsub').textContent = '按局方 M9 测试结构';
  $('#prog').style.width = last ? (last.rs >= 85 && last.ls >= 60 ? '100%' : '40%') : '0%';

  let liveHtml = '';
  if(live){
    const left = examLeft(e);
    liveHtml = `
    <button class="mbtn" id="examResume">
      <span class="ic">⏵</span>
      <span class="t">继续上次模考<small>${e.stage === 'read' ? '阅读部分' : '听力部分'} · 剩余 ${fmtTime(left)} · 已答 ${e.stage === 'read' ? Object.keys(e.rAns).length + '/' + e.paper.length : Object.keys(e.lAns).length + '/' + e.li.length}</small></span>
      <span class="r">继续</span>
    </button>`;
  }
  let lastHtml = '';
  if(last){
    lastHtml = `
    <div class="exbox" style="margin-top:14px">
      <h3>上次成绩 · ${new Date(last.at).toLocaleString('zh-CN', {month:'numeric', day:'numeric', hour:'2-digit', minute:'2-digit'})}</h3>
      <div class="exrow"><span>等级</span><b>Lv.${last.level}</b></div>
      <div class="exrow"><span>阅读</span><b>${last.rs} 分（对 ${last.rc}/${last.rn}）</b></div>
      <div class="exrow"><span>听力</span><b>${last.ls} 分（对 ${last.lc}/${last.ln}）</b></div>
      <div style="margin-top:12px"><button class="primary" style="width:100%;min-height:50px;border-radius:14px;border:none;background:#2f6fd0;color:#fff;font-size:15px;font-weight:600;font-family:inherit" id="examViewLast">查看上次成绩单</button></div>
    </div>`;
  }

  $('#main').innerHTML = `
  <div class="menu">
    <h1>模拟考试</h1>
    <div class="sub">按《航空维修技术英语等级测试指南》（AC-66-FS-010）的卷面结构出题</div>
    <div class="exbox">
      <h3>卷面结构</h3>
      <div class="exrow"><span>综合阅读</span><b>60 题 · 60 分钟</b></div>
      <div class="exrow"><span>听力</span><b>25 段 · 30 分钟</b></div>
      <div class="exrow"><span>阅读题型配比</span><b>英译汉 26 · 汉译英 16 · 英译英 18</b></div>
      <div class="exrule" style="margin-top:10px">
        等级按两部分组合评定：<br>
        4 级 = 阅读 85–100 且听力 75–100；<br>
        3 级 = 阅读 85–100 且听力 0–74；<br>
        2 级 = 阅读 60–84；1 级 = 阅读 0–59。<br>
        模考只用于自测，正式成绩以局方考试为准。
      </div>
    </div>
    ${liveHtml}
    <button class="mbtn ${live?'':''}" id="examNew">
      <span class="ic">🎓</span>
      <span class="t">开始新模考<small>${live ? '会放弃当前未完成的模考' : '随机抽题，两部分分别计时，交卷后给等级'}</small></span>
      <span class="r">${live ? '重开' : '开始'}</span>
    </button>
    ${lastHtml}
    <div class="hint">模考成绩单独记在本机，不影响日常练习的进度、错题和统计。</div>
  </div>`;

  $('#examNew').addEventListener('click', ()=>{
    const start = ()=>{ examBuild(); renderExamQuiz(); };
    if(live) askConfirm('当前有一次未完成的模考，重新开始会丢弃它，确定吗？', start);
    else start();
  });
  if($('#examResume')) $('#examResume').addEventListener('click', ()=> renderExamQuiz());
  if($('#examViewLast')) $('#examViewLast').addEventListener('click', ()=> renderExamResult());
}

/* ---- 答题界面 ---- */
function examItemOf(e){
  const isRead = e.stage === 'read';
  const ids = isRead ? e.paper : e.li;
  if(!ids.length) return null;
  let idx = e.idx || 0;
  if(idx < 0) idx = 0;
  if(idx >= ids.length) idx = ids.length - 1;
  e.idx = idx;
  return {isRead, ids, idx, raw: isRead ? byIndex(ids[idx]) : lItem(ids[idx])};
}

function renderExamQuiz(){
  const e = examNormalize();
  if(!e) return renderExamMenu();
  if(e.stage === 'done') return renderExamResult();
  const box = examItemOf(e);
  if(!box) return renderExamMenu();
  view = 'exam'; curSect = 'x';
  pushView();
  const {isRead, ids, idx, raw} = box;
  const total = ids.length;
  const answered = isRead ? Object.keys(e.rAns).length : Object.keys(e.lAns).length;
  const left = examLeft(e);
  $('#back').style.display = '';
  $('#back').onclick = ()=> goUp();
  $('#title').textContent = isRead ? '模考 · 阅读' : '模考 · 听力';
  $('#hsub').textContent = (idx+1) + '/' + total + ' · 已答 ' + answered;
  $('#prog').style.width = ((idx+1)*100/total).toFixed(1) + '%';

  let body = '';
  let opts = [];
  let picked = -1;
  if(isRead){
    const n = ids[idx], it = raw;
    const cat = qcat(n);
    picked = (e.rAns[n] === undefined) ? -1 : e.rAns[n];
    opts = it.o.map((t,i)=>'<button class="opt' + (i===picked?' sel':'') + '" data-exopt="'+i+'"><span class="k">'+letters[i]+'</span><span style="flex:1">'+esc(t)+'</span></button>');
    body = `
      <div class="qmeta"><span class="tag">${DIRLABEL[cat] || '单选题'}</span><span>第 ${n} 题</span></div>
      <div class="qtextrow"><div class="qtext">${esc(it.q)}</div><button class="spk" id="spkQ" title="朗读题干">🔊</button></div>
      <div id="opts">${opts.join('')}</div>`;
  } else {
    const it = raw;
    picked = (e.lAns[it.id] === undefined) ? -1 : e.lAns[it.id];
    body = `
      <div class="lcard">
        <div class="lhead"><span class="tag">${lTopicOf(it)}</span><span class="lheadr">${picked>=0?'已选 '+letters[picked]:'未作答'}</span></div>
        <audio id="laud" preload="none"></audio>
        <button class="lplay" id="lplay">▶ 播放录音</button>
        <div class="lrow">
          <button class="lbtn" id="lslow">0.75x 慢速</button>
          <button class="lbtn" id="lreveal">重听</button>
        </div>
        <div class="lq">${esc(it.q)}</div>
        <div class="lopts" id="lopts">${it.opts.map((o,i)=>'<button class="lopt' + (i===picked?' sel':'') + '" data-lopt="'+i+'"><span class="llet">'+letters[i]+'</span><span>'+esc(o)+'</span></button>').join('')}</div>
        <div class="ltxt" style="margin-top:8px">考试时录音只播有限的次数，这里可以反复听练耳朵。</div>
      </div>`;
  }

  const nav = `
    <div class="nav">
      <button id="exPrev">上一题</button>
      <button class="primary" id="exNext">下一题</button>
    </div>
    <div class="bigbtns">
      <button class="danger" id="exSubmit">${isRead ? '交卷 · 进入听力' : '交卷 · 出成绩'}</button>
    </div>`;

  $('#main').innerHTML = `
    <div class="exbar"><span>${isRead ? '综合阅读' : '听力'} · 第 <b>${idx+1}</b> / ${total} 题 · 已答 <b>${answered}</b></span><span class="extime" id="exTime">${fmtTime(left)}</span></div>
    ${body}
    ${nav}`;

  examStartTimer();

  if(isRead){
    $('#main').querySelectorAll('[data-exopt]').forEach(b=>{
      b.addEventListener('click', ()=>{
        e.rAns[ids[idx]] = Number(b.dataset.exopt);
        save(); renderExamQuiz();
      });
    });
    if($('#spkQ')) $('#spkQ').addEventListener('click', ()=> speakText(raw.q));
  } else {
    const audio = $('#laud');
    const setBtn = (txt)=>{ const b = $('#lplay'); if(b) b.textContent = txt; };
    const play = ()=>{
      if(!audio.src){ audio.src = lAudioSrc(raw); }
      audio.playbackRate = 1;
      try{ audio.currentTime = 0; }catch(err){}
      const pr = audio.play();
      if(pr && pr.catch) pr.catch(()=> setBtn('▶ 播放录音'));
    };
    audio.addEventListener('play', ()=> setBtn('■ 暂停'));
    audio.addEventListener('pause', ()=> setBtn('▶ 继续播放'));
    audio.addEventListener('ended', ()=> setBtn('▶ 重播'));
    $('#lplay').addEventListener('click', ()=>{ stopSpeak(); if(!audio.paused){ audio.pause(); return; } play(); });
    $('#lreveal').addEventListener('click', ()=>{ try{ audio.currentTime = 0; }catch(err){} if(audio.paused) play(); });
    $('#lslow').addEventListener('click', ()=>{ if(audio) audio.playbackRate = (audio.playbackRate === 1 ? 0.75 : 1); });
    $('#main').querySelectorAll('[data-lopt]').forEach(b=>{
      b.addEventListener('click', ()=>{
        e.lAns[ids[idx]] = Number(b.dataset.lopt);
        save(); renderExamQuiz();
      });
    });
  }

  $('#exPrev').addEventListener('click', ()=>{
    if((e.idx||0) <= 0) return;
    e.idx--; save(); renderExamQuiz();
  });
  $('#exNext').addEventListener('click', ()=>{
    if((e.idx||0) >= ids.length-1){ askConfirm('已经是最后一题，交卷吗？', ()=> isRead ? examToListening(false) : examSubmitListen()); return; }
    e.idx++; save(); renderExamQuiz();
  });
  $('#exSubmit').addEventListener('click', ()=>{
    if(isRead) examToListening(false); else examSubmitListen();
  });
}

function examToListening(auto){
  const e = examNormalize();
  if(!e || e.stage !== 'read') return;
  const doIt = ()=>{
    const spent = Math.min(EXAM_R_MIN*60, Math.max(1, EXAM_R_MIN*60 - examLeft(e)));
    e.rUsed = spent;
    e.stage = 'listen';
    e.idx = 0;
    e.lDeadline = Date.now() + EXAM_L_MIN*60*1000;
    save();
    stopSpeak();
    renderExamQuiz();
  };
  if(auto) return doIt();
  const un = e.paper.filter(n=>e.rAns[n] === undefined).length;
  if(!un) return doIt();
  askConfirm('阅读还有 ' + un + ' 题未答，确定交卷进入听力？', doIt);
}

function examSubmitListen(){
  const e = examNormalize();
  if(!e || e.stage !== 'listen') return;
  const un = e.li.filter(id=>e.lAns[id] === undefined).length;
  const doIt = ()=> examGrade(false);
  if(un) askConfirm('听力还有 ' + un + ' 段未答，确定交卷出成绩？', doIt);
  else doIt();
}

function examGrade(auto){
  const e = examNormalize();
  if(!e) return;
  examStopTimer(); stopSpeak();
  let rc = 0;
  e.paper.forEach(n=>{
    const it = byIndex(n);
    const a = e.rAns[n];
    if(a !== undefined && letters[a] === it.a) rc++;
  });
  let lc = 0;
  e.li.forEach(id=>{
    const it = lItem(id);
    const a = e.lAns[id];
    if(it && a !== undefined && a === it.ans) lc++;
  });
  const rn = e.paper.length || EXAM_R, ln = e.li.length || EXAM_L;
  const rs = Math.round(rc*100/rn), ls = Math.round(lc*100/ln);
  const lv = examLevel(rs, ls);
  e.lUsed = Math.min(EXAM_L_MIN*60, Math.max(1, (EXAM_L_MIN*60 - examLeft(e)) || 1));
  e.stage = 'done';
  e.result = {rs, ls, rc, lc, rn, ln, level:lv, rUsed:e.rUsed, lUsed:e.lUsed, at:Date.now()};
  save();
  renderExamResult();
}

function renderExamResult(){
  const e = examNormalize();
  if(!e || !e.result) return renderExamMenu();
  view = 'exres'; curSect = 'x';
  examStopTimer(); stopSpeak();
  pushView();
  const r = e.result;
  $('#back').style.display = '';
  $('#back').onclick = ()=> goUp();
  $('#title').textContent = '模考成绩';
  $('#hsub').textContent = 'Lv.' + r.level + ' · 阅读 ' + r.rs + ' · 听力 ' + r.ls;
  $('#prog').style.width = '100%';

  let need = '';
  if(r.level === 4) need = '已达最高等级（阅读 85+ 且听力 75+）。';
  else if(r.level === 3) need = '阅读已达 85+，听力还差 ' + Math.max(0, 75 - r.ls) + ' 分到 4 级。';
  else if(r.level === 2) need = '阅读还差 ' + Math.max(0, 85 - r.rs) + ' 分到 85+（可冲 3/4 级）；听力 75+ 也有利于冲 4 级。';
  else need = '阅读还差 ' + Math.max(0, 60 - r.rs) + ' 分到 2 级。';

  const wrongR = e.paper.filter(n=>{ const a = e.rAns[n]; return a !== undefined && letters[a] !== byIndex(n).a; });
  const missR = e.paper.filter(n=>e.rAns[n] === undefined);
  const wrongL = e.li.filter(id=>{ const it = lItem(id); const a = e.lAns[id]; return it && a !== undefined && a !== it.ans; });
  const missL = e.li.filter(id=>e.lAns[id] === undefined);

  const rHtml = wrongR.concat(missR).sort((a,b)=>a-b).slice(0, 80).map(n=>{
    const it = byIndex(n), a = e.rAns[n];
    const you = a === undefined ? '未答' : letters[a];
    return `<details class="exq"><summary>阅读 第 ${n} 题 · 你选 ${you} · 正确 ${it.a}</summary>
      <div class="bd"><div class="q">${esc(it.q)}</div>
      ${it.o.map((t,i)=>'<div class="'+(letters[i]===it.a?'a':'')+'">'+letters[i]+'. '+esc(t)+'</div>').join('')}
      ${it.x?'<div style="margin-top:8px">解析：'+esc(it.x)+'</div>':''}</div></details>`;
  }).join('');

  const lHtml = wrongL.concat(missL).slice(0, 40).map(id=>{
    const it = lItem(id), a = e.lAns[id];
    const you = a === undefined ? '未答' : letters[a];
    return `<details class="exq"><summary>听力 第 ${id} 段 · 你选 ${you} · 正确 ${letters[it.ans]}</summary>
      <div class="bd"><div class="q">${esc(it.q)}</div>
      <div>原文：${esc(it.script)}</div>
      <div>中文：${esc(it.zh)}</div></div></details>`;
  }).join('');

  $('#main').innerHTML = `
  <div class="exhead">
    <div class="exlv">Lv.${r.level} <small>/ 4 级</small></div>
    <div class="sub" style="margin-top:8px">${esc(EXAM_LV_DESC[r.level] || '')}</div>
  </div>
  <div class="exbox">
    <h3>成绩明细</h3>
    <div class="exrow"><span>综合阅读</span><b>${r.rs} 分 · 对 ${r.rc}/${r.rn}</b></div>
    <div class="exrow"><span>听力</span><b>${r.ls} 分 · 对 ${r.lc}/${r.ln}</b></div>
    <div class="exrow"><span>用时</span><b>阅读 ${Math.round((r.rUsed||0)/60)} 分 · 听力 ${Math.round((r.lUsed||0)/60)} 分</b></div>
    <div class="exrow"><span>距离下一级</span><b>${esc(need)}</b></div>
  </div>
  <div class="exbox">
    <h3>等级规则（AC-66-FS-010）</h3>
    <div class="exrule">
      4 级：阅读 85–100 且听力 75–100<br>
      3 级：阅读 85–100 且听力 0–74<br>
      2 级：阅读 60–84<br>
      1 级：阅读 0–59
    </div>
  </div>
  ${(rHtml || lHtml) ? '<div class="exbox"><h3>错题回顾 · 阅读 ' + (wrongR.length+missR.length) + ' · 听力 ' + (wrongL.length+missL.length) + '</h3>' + rHtml + lHtml + '</div>' : '<div class="exbox"><h3>全对</h3><div class="exrule">这次没有错题，很强。</div></div>'}
  <div class="bigbtns">
    <button id="exAgain">再考一次</button>
    <button class="danger" id="exHome">回首页</button>
  </div>`;

  $('#exAgain').addEventListener('click', ()=>{ examBuild(); renderExamQuiz(); });
  $('#exHome').addEventListener('click', ()=> backToHome());
}
"""

rep(
  "window.addEventListener('popstate', ()=>{ histPushed = false; parentView(); });",
  JS + "\nwindow.addEventListener('popstate', ()=>{ histPushed = false; parentView(); });",
  "exam js")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("written", len(s), "was", orig_len, "delta", len(s)-orig_len)

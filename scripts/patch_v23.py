# -*- coding: utf-8 -*-
"""v2.3 模板改造：
   1) 听力支持「情景对话」（一段音频多道题）
   2) 模考：阅读不出音频、听力去掉 0.75x、菜单不显示题型比例、加星标、右侧可点击题号卡
   只替换两段 JS（听力块、模考块）并在 </style> 前补 CSS。
"""
import io, sys

P = r"D:\DeepSeek\caucm9\quiz_template.html"
s = io.open(P, encoding="utf-8").read()

M_LISTEN = "/* ================= 听力部分 ================= */"
M_EXAM = "/* ================= 模考模式 ================= */"
M_POP = "window.addEventListener('popstate'"

i = s.find(M_LISTEN)
j = s.find(M_EXAM)
k = s.find(M_POP)
if min(i, j, k) < 0 or not (i < j < k):
    print("markers missing", i, j, k)
    sys.exit(1)

# ---------------- CSS ----------------
CSS_ANCHOR = ".exrule .hit{color:#5fd08a;font-weight:700}"
CSS_ADD = CSS_ANCHOR + """
.exbar{flex-wrap:wrap}
.exbarright{display:flex;align-items:center;gap:10px}
.exstar{background:#1b2230;border:1px solid #2b3a52;color:#c9d6ea;border-radius:10px;padding:7px 11px;
  font-size:13px;font-family:inherit;cursor:pointer}
.exstar.on{color:#ffcf6b;border-color:#7a5f22;background:#2a2314}
.lopt.sel{border-color:#2f6fd0;background:rgba(47,111,208,.18)}
.lopt.sel .llet{background:#2f6fd0;border-color:#2f6fd0;color:#fff}
.exwrap{display:flex;gap:14px;align-items:flex-start}
.exmain{flex:1;min-width:0}
.exside{flex:0 0 208px;position:sticky;top:10px;background:var(--card);border:1px solid var(--line);
  border-radius:14px;padding:12px;max-height:calc(100vh - 90px);overflow:auto}
.exsect{display:flex;justify-content:space-between;font-size:12px;color:var(--dim);margin:4px 0 6px}
.exsect b{color:#c9d6ea;font-weight:600}
.exgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(30px,1fr));gap:5px;margin-bottom:12px}
.excell{height:28px;border-radius:8px;border:1px solid #2b3a52;background:#151a22;color:#9aa4b2;
  font-size:12px;font-family:inherit;padding:0;cursor:pointer;position:relative}
.excell.on{background:#1d3a2a;border-color:#2f6b47;color:#9fe0b4}
.excell.cur{border-color:#4d8dff;box-shadow:0 0 0 1px #4d8dff inset;color:#fff}
.excell.mk{color:#ffcf6b;border-color:#6b5320}
.excell.mk::after{content:'★';font-size:9px;position:absolute;top:-4px;right:1px}
.excell.off{opacity:.35;cursor:default}
.excell.dis{opacity:.3;cursor:default}
@media (max-width:780px){
  .exwrap{flex-direction:column}
  .exside{flex:0 0 auto;width:100%;position:static;max-height:none;order:2}
  .exgrid{grid-template-columns:repeat(auto-fill,minmax(28px,1fr))}
}
"""
s = s.replace(CSS_ANCHOR, CSS_ADD, 1)

# ---------------- 听力块 ----------------
LISTEN_JS = r"""/* ================= 听力部分 ================= */
const LTOPIC = {system:'系统', procedure:'程序', document:'文档', safety:'安全', tool:'工具', structure:'结构'};
let lAudio = null;
let lcur = null;

/* 单句听力: {id, topic, script, zh, q, zhq, opts, ans}
   情景对话:  {id, kind:'dialog', topic, scene, lines, script, zh, qs:[{q,opts,ans,zhq}], audio}
   统一用「问题」为单位记分：单句 key = "id"，对话 key = "id#qi" */
function lQs(it){ return it.kind === 'dialog' ? (it.qs || []) : [{q: it.q, opts: it.opts, ans: it.ans, zhq: it.zhq}]; }
function lQN(it){ return lQs(it).length; }
function lIsDlg(it){ return it.kind === 'dialog'; }
function lQKey(it, qi){ return lIsDlg(it) ? (it.id + '#' + qi) : String(it.id); }
function lParseKey(k){
  const t = String(k), p = t.indexOf('#');
  if(p >= 0) return {id: Number(t.slice(0, p)), qi: Number(t.slice(p+1))};
  return {id: Number(t), qi: 0};
}
function lTotalQ(){ let n = 0; for(let i=0;i<LN;i++) n += lQN(LISTEN[i]); return n; }
function lDlgN(){ let n = 0; for(let i=0;i<LN;i++) if(lIsDlg(LISTEN[i])) n++; return n; }
function lStats(){
  let done = 0, correct = 0;
  for(const k in st.lres){ done++; if(st.lres[k] === 1) correct++; }
  return {done: done, correct: correct, wrong: done - correct,
          rate: done ? Math.round(correct * 100 / done) : 0, total: lTotalQ()};
}
function lItem(id){ for(let i=0;i<LN;i++){ if(LISTEN[i].id === id) return LISTEN[i]; } return null; }
function lAudioSrc(it){ return it.audio || ('audio/L' + String(it.id).padStart(3, '0') + '.mp3'); }
function lTopicOf(it){ return LTOPIC[it.topic] || '听力'; }

function resetLMode(mode){
  if(mode === 'lseq'){ st.lpos = 0; }
  else if(mode === 'lrand'){ st.lrandCur = null; st.lrandHist = []; }
  else if(mode === 'lwrong'){ for(const k in st.lres){ if(st.lres[k] === 0){ delete st.lres[k]; delete st.lpick[k]; } } }
  else if(mode === 'lfav'){ st.lfav = {}; }
  save(); renderLMenu();
}

function renderLMenu(){
  view = 'lmenu'; curSect = 'l'; lcur = null;
  pushView();
  const l = lStats();
  const favN = Object.keys(st.lfav || {}).length;
  $('#back').style.display = '';
  $('#back').onclick = ()=> goUp();
  $('#title').textContent = '听力练习';
  $('#hsub').textContent = LN + ' 段 · ' + l.total + ' 题';
  $('#prog').style.width = (l.done * 100 / Math.max(1, l.total)).toFixed(1) + '%';
  $('#main').innerHTML = `
  <div class="menu">
    <h1>听力练习</h1>
    <div class="sub">${LN} 段维修英语（含 ${lDlgN()} 段情景对话）· 已听 ${l.done}/${l.total} 题 · 正确率 ${l.rate}%</div>
    <div class="statrow">
      <div class="stat"><b>${l.done}</b><span>已听题数</span></div>
      <div class="stat"><b>${l.rate}%</b><span>正确率</span></div>
      <div class="stat"><b>${l.wrong}</b><span>错题</span></div>
    </div>
    <button class="mbtn" data-act="lseq">
      <span class="ic">▶</span>
      <span class="t">顺序听力<small>从第 ${Math.min((st.lpos||0)+1, LN)} 段继续 · 可跳题</small></span>
      <span class="r">${l.done}/${l.total}</span>
    </button>
    <button class="mbtn" data-act="lrand">
      <span class="ic">🎲</span>
      <span class="t">随机听力<small>下一段随机抽，做完看结果</small></span>
      <span class="r">↻</span>
    </button>
    <button class="mbtn ${l.wrong?'':'dim'}" data-act="lwrong">
      <span class="ic">✗</span>
      <span class="t">听力错题本<small>只听做错的题，做对后自动移出</small></span>
      <span class="r">${l.wrong} 题</span>
    </button>
    <button class="mbtn ${favN?'':'dim'}" data-act="lfav">
      <span class="ic">★</span>
      <span class="t">听力收藏本<small>听到重点段落点 ★ 收藏</small></span>
      <span class="r">${favN} 段</span>
    </button>
    <div class="hint">单句听力在 1–${LN - lDlgN()} 段；情景对话在最后 ${lDlgN()} 段（第 ${LN - lDlgN() + 1}–${LN} 段，一段录音 2–3 道题）。可重复播放、0.75 倍慢速；答完显示原文与中文。</div>
    <div class="bigbtns">
      <button id="resetLProg">重置听力进度</button>
      <button class="danger" id="resetLAll">清空听力数据</button>
    </div>
  </div>`;
  $('#main').querySelectorAll('[data-act]').forEach(b=>{
    b.addEventListener('click', ()=> startListen(b.dataset.act));
  });
  $('#resetLProg').addEventListener('click', (e)=>{
    e.preventDefault();
    armConfirm(e.currentTarget, '重置听力进度', ()=>{ resetListening(false); renderLMenu(); });
  });
  $('#resetLAll').addEventListener('click', (e)=>{
    e.preventDefault();
    armConfirm(e.currentTarget, '清空听力数据', ()=>{ resetListening(true); renderLMenu(); });
  });
  attachResets(resetLMode);
}

function startListen(mode){
  if(!LN) return;
  if(mode === 'lseq'){
    let i = Math.min(st.lpos || 0, LN - 1); if(i < 0) i = 0;
    st.lpos = i; save();
    renderLQuiz('lseq');
  } else if(mode === 'lrand'){
    st.lrandHist = st.lrandHist || [];
    if(!st.lrandCur){ st.lrandCur = LISTEN[Math.floor(Math.random() * LN)].id; save(); }
    renderLQuiz('lrand');
  } else if(mode === 'lwrong'){
    const keys = [];
    for(const k in st.lres){ if(st.lres[k] === 0) keys.push(k); }
    if(!keys.length){ alert('还没有听力错题'); return; }
    keys.sort((a, b)=>{ const A = lParseKey(a), B = lParseKey(b); return A.id - B.id || A.qi - B.qi; });
    lcur = {list: keys, idx: 0, kind: 'lwrong'};
    renderLQuiz('lwrong');
  } else if(mode === 'lfav'){
    const f = Object.keys(st.lfav || {}).map(Number).sort((a, b)=>a - b);
    if(!f.length){ alert('还没有收藏的听力'); return; }
    lcur = {list: f.map(String), idx: 0, kind: 'lfav'};
    renderLQuiz('lfav');
  }
}

function lNextId(mode, it){
  if(mode === 'lseq'){ const i = Math.min((st.lpos || 0) + 1, LN - 1); st.lpos = i; save(); return LISTEN[i].id; }
  if(mode === 'lrand'){
    st.lrandHist = st.lrandHist || [];
    let cand = LISTEN.filter(x=>x.id !== it.id);
    const doneQ = (x)=>{ const ks = lQs(x).map((_, qi)=>lQKey(x, qi)); return ks.every(k=>st.lres[k] !== undefined); };
    const fresh = cand.filter(x=>!doneQ(x));
    const arr = fresh.length ? fresh : cand;
    const nx = arr[Math.floor(Math.random() * arr.length)];
    st.lrandHist.push(it.id);
    if(st.lrandHist.length > 200) st.lrandHist.shift();
    st.lrandCur = nx.id; save();
    return nx.id;
  }
  if(lcur && lcur.list.length){
    let idx = lcur.idx + 1;
    if(idx >= lcur.list.length){ alert('这是最后一题了'); return it.id; }
    lcur.idx = idx;
    return lParseKey(lcur.list[idx]).id;
  }
  return it.id;
}

function lPrevId(mode, it){
  if(mode === 'lseq'){ const i = Math.max(0, (st.lpos || 0) - 1); st.lpos = i; save(); return LISTEN[i].id; }
  if(mode === 'lrand'){
    st.lrandHist = st.lrandHist || [];
    if(!st.lrandHist.length){ alert('已经是第一段了'); return it.id; }
    const p = st.lrandHist.pop();
    st.lrandCur = p; save();
    return p;
  }
  if(lcur && lcur.list.length){
    let idx = lcur.idx - 1;
    if(idx < 0){ alert('已经是第一题了'); return it.id; }
    lcur.idx = idx;
    return lParseKey(lcur.list[idx]).id;
  }
  return it.id;
}

function renderLQuiz(mode){
  view = 'lquiz'; curSect = 'l';
  pushView();
  if(lAudio){ try{ lAudio.pause(); }catch(e){} lAudio = null; }
  let it = null, posText = '', forceQi = null;
  if(mode === 'lseq'){
    let i = Math.min(st.lpos || 0, LN - 1); if(i < 0) i = 0;
    it = LISTEN[i]; posText = (i + 1) + '/' + LN;
  } else if(mode === 'lrand'){
    it = lItem(st.lrandCur) || LISTEN[0];
    posText = '已听 ' + lStats().done + '/' + lStats().total;
  } else if(lcur && lcur.list.length){
    const pk = lParseKey(lcur.list[lcur.idx]);
    it = lItem(pk.id) || LISTEN[0];
    forceQi = pk.qi;
    posText = (lcur.idx + 1) + '/' + lcur.list.length;
  } else { renderLMenu(); return; }

  st.lqi = st.lqi || {};
  const total = lQN(it);
  let qi = (forceQi !== null) ? forceQi : (st.lqi[it.id] || 0);
  if(qi < 0) qi = 0;
  if(qi >= total) qi = total - 1;
  const qObj = lQs(it)[qi];
  const key = lQKey(it, qi);
  const ans = st.lres[key];
  const picked = st.lpick[key];
  const done = ans !== undefined;
  const fav = !!(st.lfav && st.lfav[it.id]);
  const titles = {lseq:'顺序听力', lrand:'随机听力', lwrong:'听力错题本', lfav:'听力收藏本'};

  $('#back').style.display = '';
  $('#back').onclick = ()=> goUp();
  $('#title').textContent = titles[mode] || '听力练习';
  $('#hsub').textContent = posText + ' · ' + lTopicOf(it) + (lIsDlg(it) ? ' · 对话 ' + (qi+1) + '/' + total + ' 题' : '');
  $('#prog').style.width = (lStats().done * 100 / Math.max(1, lStats().total)).toFixed(1) + '%';

  const optsHtml = qObj.opts.map((o, i)=>
    '<button class="lopt' + (done && i === qObj.ans ? ' ok' : (done && i === picked ? ' bad' : '')) + '" data-lopt="' + i + '">' +
    '<span class="llet">' + letters[i] + '</span><span>' + esc(o) + '</span></button>').join('');
  const resHtml = done ? ('<div class="lres on"><div class="lr ' + (ans === 1 ? 'g' : 'r') + '">' +
      (ans === 1 ? '✓ 答对了' : '✗ 答错了，正确答案是 ' + letters[qObj.ans]) + '</div>' +
      (lIsDlg(it) ? '<div class="ltxt"><b>对话原文：</b>' + esc(it.script).replace(/\n/g, '<br>') + '</div>' : '<div><b>原文：</b>' + esc(it.script) + '</div>') +
      '<div class="ltxt"><b>中文：</b>' + esc(it.zh).replace(/\n/g, '<br>') + '</div>' +
      '<div class="ltxt"><b>问题：</b>' + esc(qObj.q) + ' / ' + esc(qObj.zhq || '') + '</div></div>') : '';

  $('#main').innerHTML = `
  <div class="lcard">
    <div class="lhead"><span class="tag">${lIsDlg(it) ? '情景对话' : lTopicOf(it)}</span>
      <span class="lheadr">${done ? (ans === 1 ? '✓ 已答对' : '✗ 已答错') : '未作答'}</span></div>
    ${lIsDlg(it) ? '<div class="ltxt" style="margin:-4px 0 10px">' + esc(it.scene) + ' · 一段录音共 ' + total + ' 题，现在是第 ' + (qi+1) + ' 题</div>' : ''}
    <audio id="laud" preload="none"></audio>
    <button class="lplay" id="lplay">▶ 播放录音</button>
    <div class="lrow">
      <button class="lbtn ${st.lslow?'on':''}" id="lslow">0.75x 慢速</button>
      <button class="lbtn" id="lreveal">看原文</button>
      <button class="lbtn ${fav?'on':''}" id="lfavb">${fav?'★ 已收藏':'☆ 收藏'}</button>
    </div>
    <div class="lq">${esc(qObj.q)}${qObj.zhq ? '<span class="ltxt">（' + esc(qObj.zhq) + '）</span>' : ''}</div>
    <div class="lopts" id="lopts">${optsHtml}</div>
    ${resHtml}
    <div class="lnav">
      <button id="lprev">${qi > 0 ? '上一题' : '上一段'}</button>
      <button class="primary" id="lnext">${qi + 1 < total ? '下一题' : '下一段'}</button>
    </div>
    ${mode === 'lseq' ? '<div class="jump"><input id="jumpL" type="number" inputmode="numeric" min="1" max="'+LN+'" placeholder="跳到第几段（1-'+LN+'）"/><button id="jumpLGo">跳转</button></div>' : ''}
  </div>`;

  const audio = $('#laud');
  lAudio = audio;
  const setBtn = (txt)=>{ const b = $('#lplay'); if(b) b.textContent = txt; };
  const play = ()=>{
    if(!audio.src){ audio.src = lAudioSrc(it); }
    audio.playbackRate = st.lslow ? 0.75 : 1;
    try{ audio.currentTime = 0; }catch(e){}
    const pr = audio.play();
    if(pr && pr.catch) pr.catch(()=>{ setBtn('▶ 播放录音'); });
  };
  audio.addEventListener('play', ()=> setBtn('■ 暂停'));
  audio.addEventListener('pause', ()=> setBtn('▶ 继续播放'));
  audio.addEventListener('ended', ()=> setBtn('▶ 重播'));
  $('#lplay').addEventListener('click', ()=>{
    stopSpeak();
    if(!audio.paused){ audio.pause(); return; }
    play();
  });
  $('#lslow').addEventListener('click', ()=>{
    st.lslow = !st.lslow; save();
    audio.playbackRate = st.lslow ? 0.75 : 1;
    $('#lslow').classList.toggle('on', st.lslow);
    $('#lslow').textContent = '0.75x 慢速' + (st.lslow ? ' · 开' : '');
  });
  $('#lreveal').addEventListener('click', ()=>{
    const box = document.querySelector('.lres');
    if(box){ box.classList.add('on'); }
    else {
      const d = document.createElement('div');
      d.className = 'lres on';
      d.innerHTML = '<div class="ltxt"><b>' + (lIsDlg(it) ? '对话原文：' : '原文：') + '</b>' + esc(it.script).replace(/\n/g, '<br>') +
        '</div><div class="ltxt"><b>中文：</b>' + esc(it.zh).replace(/\n/g, '<br>') + '</div>';
      document.querySelector('.lopts').after(d);
    }
  });
  $('#lfavb').addEventListener('click', ()=>{
    if(st.lfav[it.id]) delete st.lfav[it.id]; else st.lfav[it.id] = 1;
    save(); renderLQuiz(mode);
  });
  $('#main').querySelectorAll('[data-lopt]').forEach(b=>{
    b.addEventListener('click', ()=>{
      if(st.lres[key] !== undefined) return;
      const i = Number(b.dataset.lopt);
      st.lres[key] = (i === qObj.ans) ? 1 : 0;
      st.lpick[key] = i;
      save();
      renderLQuiz(mode);
    });
  });
  $('#lnext').addEventListener('click', ()=>{
    if(qi + 1 < total){ st.lqi[it.id] = qi + 1; save(); renderLQuiz(mode); return; }
    st.lqi[it.id] = 0;
    const nx = lNextId(mode, it);
    if(nx === it.id && (mode === 'lwrong' || mode === 'lfav')) return;
    save();
    renderLQuiz(mode);
  });
  $('#lprev').addEventListener('click', ()=>{
    if(qi > 0){ st.lqi[it.id] = qi - 1; save(); renderLQuiz(mode); return; }
    const pv = lPrevId(mode, it);
    if(pv === it.id) return;
    st.lqi[pv] = 0;
    save();
    renderLQuiz(mode);
  });
  if($('#jumpLGo')) $('#jumpLGo').addEventListener('click', ()=>{
    const n = parseInt($('#jumpL').value, 10);
    if(!n || n < 1 || n > LN){ alert('请输入 1 - ' + LN); return; }
    st.lpos = n - 1; save(); renderLQuiz('lseq');
  });
}

"""

# ---------------- 模考块 ----------------
EXAM_JS = r"""/* ================= 模考模式 ================= */
const EXAM_R = 60;          // 阅读题量
const EXAM_L = 25;          // 听力题量（按“问题”计，情景对话一段可出多题）
const EXAM_R_MIN = 60;
const EXAM_L_MIN = 30;
/* 官方真题比例约英译汉 48.7% / 汉译英 31% / 英译英 20.3%，
   模考把英译英略提到 30%，阅读 60 题 → 26 / 16 / 18 */
const EXAM_MIX = {e2c: 26, c2e: 16, e2e: 18};
let examTimer = null;

function examBlank(){
  return {paper: [], li: [], rAns: {}, lAns: {}, mark: {}, idx: 0, stage: 'read',
          rDeadline: 0, lDeadline: 0, rUsed: 0, lUsed: 0, result: null, createdAt: 0};
}
function examNormalize(){
  if(!st.exam || typeof st.exam !== 'object'){ st.exam = null; return null; }
  const e = st.exam, d = examBlank();
  for(const k in d){ if(e[k] === undefined || e[k] === null) e[k] = d[k]; }
  if(!Array.isArray(e.paper)) e.paper = [];
  if(!Array.isArray(e.li)) e.li = [];
  if(!e.rAns || typeof e.rAns !== 'object') e.rAns = {};
  if(!e.lAns || typeof e.lAns !== 'object') e.lAns = {};
  if(!e.mark || typeof e.mark !== 'object') e.mark = {};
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
function examRKey(n){ return 'r' + n; }
function examLKey(id, qi){ return 'l' + id + '#' + qi; }
function examQOf(entry){
  const it = lItem(entry.id);
  if(!it) return null;
  const qs = lQs(it);
  return {it: it, q: qs[entry.qi] || qs[0], qi: entry.qi || 0};
}
function examBuild(){
  const e = examBlank();
  e.createdAt = Date.now();
  const pools = {e2c: examShuffle(qPoolByCat('e2c')), c2e: examShuffle(qPoolByCat('c2e')), e2e: examShuffle(qPoolByCat('e2e'))};
  const paper = [];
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

  // 听力：先抽若干段情景对话（每段 2–3 题），再用单句补满 25 题
  const dlgs = examShuffle(LISTEN.filter(x=>lIsDlg(x)));
  const sngs = examShuffle(LISTEN.filter(x=>!(x.id >= 1001)));
  const li = [];
  for(let i=0;i<dlgs.length;i++){
    const d = dlgs[i];
    const qs = lQs(d);
    for(let qi=0;qi<qs.length;qi++) li.push({id: d.id, qi: qi});
    if(li.length >= 16) break;
  }
  for(let i=0;i<sngs.length && li.length<EXAM_L;i++) li.push({id: sngs[i].id, qi: 0});
  e.li = li.slice(0, EXAM_L);
  if(!e.li.length){ e.li = [{id: LISTEN[0].id, qi: 0}]; }
  e.rDeadline = Date.now() + EXAM_R_MIN * 60 * 1000;
  e.stage = 'read'; e.idx = 0; e.mark = {};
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
  if(e.stage === 'read') return Math.max(0, Math.round((e.rDeadline - Date.now()) / 1000));
  if(e.stage === 'listen') return Math.max(0, Math.round((e.lDeadline - Date.now()) / 1000));
  return 0;
}
function fmtTime(sec){
  const m = Math.floor(sec / 60), s = sec % 60;
  return (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
}
function fmtDur(sec){
  sec = Math.max(0, Math.round(sec || 0));
  const m = Math.floor(sec / 60), s = sec % 60;
  return (m ? m + ' 分 ' : '') + s + ' 秒';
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

/* 右侧题号卡 */
function examSideHtml(e){
  const isRead = e.stage === 'read';
  const rCells = e.paper.map((n, i)=>{
    const answered = e.rAns[n] !== undefined;
    const cur = isRead && (e.idx === i);
    const mk = e.mark[examRKey(n)];
    return '<button class="excell' + (answered ? ' on' : '') + (cur ? ' cur' : '') + (mk ? ' mk' : '') +
      (isRead ? '' : ' dis') + '" data-jumpr="' + i + '">' + (i + 1) + '</button>';
  }).join('');
  const lCells = e.li.map((entry, i)=>{
    const k = examLKey(entry.id, entry.qi);
    const answered = e.lAns[k] !== undefined;
    const cur = !isRead && (e.idx === i);
    const mk = e.mark[k];
    return '<button class="excell' + (answered ? ' on' : '') + (cur ? ' cur' : '') + (mk ? ' mk' : '') +
      (isRead ? ' dis' : '') + '" data-jumpl="' + i + '">' + (i + 1) + '</button>';
  }).join('');
  const rDone = e.paper.filter(n=>e.rAns[n] !== undefined).length;
  const lDone = e.li.filter(x=>e.lAns[examLKey(x.id, x.qi)] !== undefined).length;
  return '<div class="exsect"><b>阅读 · ' + e.paper.length + ' 题</b><span>' + rDone + '/' + e.paper.length + '</span></div>' +
    '<div class="exgrid">' + rCells + '</div>' +
    '<div class="exsect"><b>听力 · ' + e.li.length + ' 题</b><span>' + lDone + '/' + e.li.length + '</span></div>' +
    '<div class="exgrid">' + lCells + '</div>' +
    '<div class="hint" style="margin-top:6px">点题号直接跳转；★ 是你标记的题。</div>';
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
      <div class="exrow"><span>听力</span><b>25 题 · 30 分钟</b></div>
      <div class="exrule" style="margin-top:10px">
        阅读部分不出语音，听力部分只有录音（不能调慢速）。<br>
        答题时可以点右侧题号直接跳转，也可点 ☆ 标记题号，最后回看。<br>
        等级按两部分组合评定：<br>
        4 级 = 阅读 85–100 且听力 75–100；<br>
        3 级 = 阅读 85–100 且听力 0–74；<br>
        2 级 = 阅读 60–84；1 级 = 阅读 0–59。<br>
        模考只用于自测，正式成绩以局方考试为准。
      </div>
    </div>
    ${liveHtml}
    <button class="mbtn" id="examNew">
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
function renderExamQuiz(){
  const e = examNormalize();
  if(!e) return renderExamMenu();
  if(e.stage === 'done') return renderExamResult();
  const isRead = e.stage === 'read';
  const total = isRead ? e.paper.length : e.li.length;
  if(!total) return renderExamMenu();
  if(e.idx < 0) e.idx = 0;
  if(e.idx >= total) e.idx = total - 1;
  view = 'exam'; curSect = 'x';
  pushView();
  stopSpeak();

  const left = examLeft(e);
  const key = isRead ? examRKey(e.paper[e.idx]) : examLKey(e.li[e.idx].id, e.li[e.idx].qi);
  const marked = !!e.mark[key];
  const answered = isRead ? Object.keys(e.rAns).length : Object.keys(e.lAns).length;

  let body = '', curAnswered = false;

  if(isRead){
    const n = e.paper[e.idx];
    const it = byIndex(n);
    const cat = qcat(n);
    const picked = (e.rAns[n] === undefined) ? -1 : e.rAns[n];
    curAnswered = picked >= 0;
    body = `
      <div class="qmeta"><span class="tag">${DIRLABEL[cat] || '单选题'}</span><span>第 ${n} 题</span>
        ${marked ? '<span class="tag" style="color:#ffcf6b">★ 已标记</span>' : ''}</div>
      <div class="qtextrow"><div class="qtext">${esc(it.q)}</div></div>
      <div id="opts">${it.o.map((t, i)=>'<button class="opt' + (i === picked ? ' sel' : '') + '" data-exopt="' + i + '"><span class="k">' + letters[i] + '</span><span style="flex:1">' + esc(t) + '</span></button>').join('')}</div>`;
  } else {
    const entry = e.li[e.idx];
    const it = lItem(entry.id);
    const qs = lQs(it);
    const qObj = qs[entry.qi] || qs[0];
    const picked = (e.lAns[key] === undefined) ? -1 : e.lAns[key];
    curAnswered = picked >= 0;
    body = `
      <div class="lcard">
        <div class="lhead"><span class="tag">${lIsDlg(it) ? '情景对话' : lTopicOf(it)}</span>
          <span class="lheadr">${picked >= 0 ? '已选 ' + letters[picked] : '未作答'}</span></div>
        ${lIsDlg(it) ? '<div class="ltxt" style="margin:-4px 0 10px">' + esc(it.scene) + ' · 第 ' + (entry.qi + 1) + '/' + qs.length + ' 题</div>' : ''}
        ${marked ? '<div class="ltxt" style="color:#ffcf6b;margin-bottom:8px">★ 已标记</div>' : ''}
        <audio id="laud" preload="none"></audio>
        <button class="lplay" id="lplay">▶ 播放录音</button>
        <div class="lrow"><button class="lbtn" id="lreveal">重听</button></div>
        <div class="lq">${esc(qObj.q)}${qObj.zhq ? '<span class="ltxt">（' + esc(qObj.zhq) + '）</span>' : ''}</div>
        <div class="lopts" id="lopts">${qObj.opts.map((o, i)=>'<button class="lopt' + (i === picked ? ' sel' : '') + '" data-lopt="' + i + '"><span class="llet">' + letters[i] + '</span><span>' + esc(o) + '</span></button>').join('')}</div>
        <div class="ltxt" style="margin-top:8px">考试时录音只播有限的次数，这里可以反复听练耳朵。</div>
      </div>`;
  }

  $('#back').style.display = '';
  $('#back').onclick = ()=> goUp();
  $('#title').textContent = isRead ? '模考 · 阅读' : '模考 · 听力';
  $('#hsub').textContent = (e.idx + 1) + '/' + total + ' · 已答 ' + answered;
  $('#prog').style.width = ((e.idx + 1) * 100 / total).toFixed(1) + '%';

  $('#main').innerHTML = `
    <div class="exbar">
      <span>${isRead ? '综合阅读' : '听力'} · 第 <b>${e.idx + 1}</b> / ${total} 题 · 已答 <b>${answered}</b></span>
      <span class="exbarright">
        <button class="exstar ${marked ? 'on' : ''}" id="exMark">${marked ? '★ 已标记' : '☆ 标记'}</button>
        <span class="extime" id="exTime">${fmtTime(left)}</span>
      </span>
    </div>
    <div class="exwrap">
      <div class="exmain">
        ${body}
        <div class="nav">
          <button id="exPrev">上一题</button>
          <button class="primary" id="exNext">下一题</button>
        </div>
        <div class="bigbtns">
          <button class="danger" id="exSubmit">${isRead ? '交卷 · 进入听力' : '交卷 · 出成绩'}</button>
        </div>
      </div>
      <aside class="exside" id="exSide">${examSideHtml(e)}</aside>
    </div>`;

  examStartTimer();

  $('#exMark').addEventListener('click', ()=>{
    if(e.mark[key]) delete e.mark[key]; else e.mark[key] = 1;
    save(); renderExamQuiz();
  });

  $('#exSide').querySelectorAll('[data-jumpr]').forEach(b=>{
    b.addEventListener('click', ()=>{
      if(e.stage !== 'read') return;
      e.idx = Number(b.dataset.jumpr); save(); renderExamQuiz();
    });
  });
  $('#exSide').querySelectorAll('[data-jumpl]').forEach(b=>{
    b.addEventListener('click', ()=>{
      if(e.stage !== 'listen') return;
      e.idx = Number(b.dataset.jumpl); save(); renderExamQuiz();
    });
  });

  if(isRead){
    $('#main').querySelectorAll('[data-exopt]').forEach(b=>{
      b.addEventListener('click', ()=>{
        e.rAns[e.paper[e.idx]] = Number(b.dataset.exopt);
        save(); renderExamQuiz();
      });
    });
  } else {
    const audio = $('#laud');
    const setBtn = (txt)=>{ const b = $('#lplay'); if(b) b.textContent = txt; };
    const play = ()=>{
      if(!audio.src){ audio.src = lAudioSrc(lItem(e.li[e.idx].id)); }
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
    $('#main').querySelectorAll('[data-lopt]').forEach(b=>{
      b.addEventListener('click', ()=>{
        e.lAns[key] = Number(b.dataset.lopt);
        save(); renderExamQuiz();
      });
    });
  }

  $('#exPrev').addEventListener('click', ()=>{
    if(e.idx <= 0) return;
    e.idx--; save(); renderExamQuiz();
  });
  $('#exNext').addEventListener('click', ()=>{
    if(e.idx >= total - 1){
      askConfirm('已经是最后一题，交卷吗？', ()=> isRead ? examToListening(false) : examSubmitListen());
      return;
    }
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
    const spent = Math.min(EXAM_R_MIN * 60, Math.max(1, EXAM_R_MIN * 60 - examLeft(e)));
    e.rUsed = spent;
    e.stage = 'listen';
    e.idx = 0;
    e.lDeadline = Date.now() + EXAM_L_MIN * 60 * 1000;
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
  const un = e.li.filter(x=>e.lAns[examLKey(x.id, x.qi)] === undefined).length;
  const doIt = ()=> examGrade(false);
  if(un) askConfirm('听力还有 ' + un + ' 题未答，确定交卷出成绩？', doIt);
  else doIt();
}

function examGrade(auto){
  const e = examNormalize();
  if(!e) return;
  examStopTimer(); stopSpeak();
  let rc = 0;
  e.paper.forEach(n=>{
    const it = byIndex(n), a = e.rAns[n];
    if(a !== undefined && letters[a] === it.a) rc++;
  });
  let lc = 0;
  e.li.forEach(x=>{
    const it = lItem(x.id);
    if(!it) return;
    const qb = lQs(it)[x.qi];
    const a = e.lAns[examLKey(x.id, x.qi)];
    if(qb && a !== undefined && a === qb.ans) lc++;
  });
  const rn = e.paper.length || EXAM_R, ln = e.li.length || EXAM_L;
  const rs = Math.round(rc * 100 / rn), ls = Math.round(lc * 100 / ln);
  const lv = examLevel(rs, ls);
  e.lUsed = Math.min(EXAM_L_MIN * 60, Math.max(1, (EXAM_L_MIN * 60 - examLeft(e)) || 1));
  e.stage = 'done';
  e.result = {rs: rs, ls: ls, rc: rc, lc: lc, rn: rn, ln: ln, level: lv, rUsed: e.rUsed, lUsed: e.lUsed, at: Date.now()};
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
  const wrongL = [], missL = [];
  e.li.forEach(x=>{
    const it = lItem(x.id);
    if(!it) return;
    const qb = lQs(it)[x.qi];
    const a = e.lAns[examLKey(x.id, x.qi)];
    if(a === undefined) missL.push(x);
    else if(a !== qb.ans) wrongL.push(x);
  });

  const rHtml = wrongR.concat(missR).sort((a, b)=>a - b).slice(0, 80).map(n=>{
    const it = byIndex(n), a = e.rAns[n];
    const you = a === undefined ? '未答' : letters[a];
    return '<details class="exq"><summary>阅读 第 ' + n + ' 题 · 你选 ' + you + ' · 正确 ' + it.a + '</summary>' +
      '<div class="bd"><div class="q">' + esc(it.q) + '</div>' +
      it.o.map((t, i)=>'<div class="' + (letters[i] === it.a ? 'a' : '') + '">' + letters[i] + '. ' + esc(t) + '</div>').join('') +
      (it.x ? '<div style="margin-top:8px">解析：' + esc(it.x) + '</div>' : '') + '</div></details>';
  }).join('');

  const lHtml = wrongL.concat(missL).slice(0, 60).map(x=>{
    const it = lItem(x.id);
    const qb = lQs(it)[x.qi];
    const a = e.lAns[examLKey(x.id, x.qi)];
    const you = a === undefined ? '未答' : letters[a];
    const no = e.li.indexOf(x) + 1;
    return '<details class="exq"><summary>听力 第 ' + no + ' 题' + (lIsDlg(it) ? '（情景对话）' : '') + ' · 你选 ' + you + ' · 正确 ' + letters[qb.ans] + '</summary>' +
      '<div class="bd"><div class="q">' + esc(qb.q) + (qb.zhq ? ' / ' + esc(qb.zhq) : '') + '</div>' +
      '<div>' + qb.opts.map((o, i)=>letters[i] + '. ' + esc(o)).join('　') + '</div>' +
      '<div style="margin-top:6px">原文：' + esc(it.script).replace(/\n/g, '<br>') + '</div>' +
      '<div>中文：' + esc(it.zh).replace(/\n/g, '<br>') + '</div></div></details>';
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
    <div class="exrow"><span>用时</span><b>${fmtDur(r.rUsed)} · ${fmtDur(r.lUsed)}</b></div>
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
  ${(rHtml || lHtml) ? '<div class="exbox"><h3>错题回顾 · 阅读 ' + (wrongR.length + missR.length) + ' · 听力 ' + (wrongL.length + missL.length) + '</h3>' + rHtml + lHtml + '</div>' : '<div class="exbox"><h3>全对</h3><div class="exrule">这次没有错题，很强。</div></div>'}
  <div class="bigbtns">
    <button id="exAgain">再考一次</button>
    <button class="danger" id="exHome">回首页</button>
  </div>`;

  $('#exAgain').addEventListener('click', ()=>{ examBuild(); renderExamQuiz(); });
  $('#exHome').addEventListener('click', ()=> backToHome());
}

"""

s = s[:i] + LISTEN_JS + s[j:]
# 重新定位模考块（长度变化后重算）
j2 = s.find(M_EXAM)
k2 = s.find(M_POP)
if j2 < 0 or k2 < 0:
    print("markers lost")
    sys.exit(1)
s = s[:j2] + EXAM_JS + s[k2:]

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("template rewritten", len(s))

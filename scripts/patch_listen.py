# -*- coding: utf-8 -*-
"""Patch quiz_template.html: add listening module (audio from assets/audio)."""
import io, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, "quiz_template.html")
s = io.open(P, encoding="utf-8").read()

def rep(old, new, label):
    global s
    assert s.count(old) == 1, (label, s.count(old))
    s = s.replace(old, new)
    print("patched:", label)

# ---------- 1. constants ----------
rep("const VOCAB = __VOCAB__;\n",
    "const VOCAB = __VOCAB__;\nconst LISTEN = __LISTEN__;\nconst LN = LISTEN.length;\n",
    "consts")

# ---------- 2. blankState ----------
rep("          vres:{}, vpick:{}, vsel:{}, vp:{vec:0, vce:0, vee:0}, vfav:{}, vcut:{}};",
    "          vres:{}, vpick:{}, vsel:{}, vp:{vec:0, vce:0, vee:0}, vfav:{}, vcut:{},\n"
    "          lres:{}, lfav:{}, lpos:0, lrandCur:null, lrandHist:[], lslow:false};",
    "blankState")

# ---------- 3. ensureState ----------
rep("  if(!s.qcat || typeof s.qcat !== 'object') s.qcat = {e2c:0, c2e:0, e2e:0};",
    "  if(!s.qcat || typeof s.qcat !== 'object') s.qcat = {e2c:0, c2e:0, e2e:0};\n"
    "  if(!s.lres || typeof s.lres !== 'object') s.lres = {};\n"
    "  if(!s.lfav || typeof s.lfav !== 'object') s.lfav = {};\n"
    "  if(!Array.isArray(s.lrandHist)) s.lrandHist = [];\n"
    "  if(typeof s.lpos !== 'number') s.lpos = 0;",
    "ensureState")

# ---------- 4. resetListening ----------
rep("function resetQuestion(n){ delete st.res[n]; delete st.pick[n]; save(); }",
    "function resetListening(clearMarks){\n"
    "  st.lres = {}; st.lpos = 0; st.lrandCur = null; st.lrandHist = [];\n"
    "  if(clearMarks){ st.lfav = {}; }\n"
    "  save();\n"
    "}\n\n"
    "function resetQuestion(n){ delete st.res[n]; delete st.pick[n]; save(); }",
    "resetListening")

# ---------- 5. parentView ----------
rep("  if(view==='quiz' || view==='vocab'){ (curSect==='w') ? renderWMenu() : renderQMenu(); return; }",
    "  if(view==='lquiz'){ renderLMenu(); return; }\n"
    "  if(view==='quiz' || view==='vocab'){ (curSect==='w') ? renderWMenu() : renderQMenu(); return; }",
    "parentView")

# ---------- 6. home ----------
rep('    <button class="homecard" id="goW">\n'
    '      <span class="ic">📖</span>\n'
    '      <span class="t">单词练习<small>共 ${VN} 个高频词，卡片 / 英译汉 / 汉译英 / 英译英</small></span>\n'
    '      <span class="r">${vs.k+vs.u}/${VN}</span>\n'
    '    </button>',
    '    <button class="homecard" id="goW">\n'
    '      <span class="ic">📖</span>\n'
    '      <span class="t">单词练习<small>共 ${VN} 个高频词，卡片 / 英译汉 / 汉译英 / 英译英</small></span>\n'
    '      <span class="r">${vs.k+vs.u}/${VN}</span>\n'
    '    </button>\n'
    '    <button class="homecard" id="goL">\n'
    '      <span class="ic">🎧</span>\n'
    '      <span class="t">听力练习<small>共 ${LN} 段维修英语听力，神经语音朗读，可重复听</small></span>\n'
    '      <span class="r">${lStats().done}/${LN}</span>\n'
    '    </button>',
    "home card")

rep("  $('#goW').addEventListener('click', ()=> renderWMenu());",
    "  $('#goW').addEventListener('click', ()=> renderWMenu());\n"
    "  $('#goL').addEventListener('click', ()=> renderLMenu());",
    "home handler")

rep("  $('#hsub').textContent = TOTAL + ' 题 · ' + VN + ' 词';",
    "  $('#hsub').textContent = TOTAL + ' 题 · ' + VN + ' 词 · ' + LN + ' 段听力';",
    "hsub")

# ---------- 7. startMode hook ----------
rep("function startMode(mode){\n  if(mode==='seq'){",
    "function startMode(mode){\n"
    "  if(mode==='lseq' || mode==='lrand' || mode==='lwrong' || mode==='lfav'){ return startListen(mode); }\n"
    "  if(mode==='seq'){",
    "startMode hook")

# ---------- 8. CSS ----------
CSS = """
/* ---- listening ---- */
.lcard{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px;margin-bottom:14px}
.lhead{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:12px;flex-wrap:wrap}
.lplay{width:100%;min-height:64px;border-radius:16px;border:1px solid #2b4a7a;background:#14233c;color:#cfe4ff;
  font-size:19px;font-weight:700;font-family:inherit;cursor:pointer;margin-bottom:10px}
.lplay:active{background:#1b3358}
.lrow{display:flex;gap:10px;margin-bottom:12px}
.lbtn{flex:1;min-height:48px;border-radius:12px;border:1px solid var(--line);background:var(--card2,#1b1f27);
  color:var(--fg,#e8eaed);font-size:14px;font-family:inherit;cursor:pointer}
.lbtn.on{border-color:var(--accent);color:var(--accent);background:#12283a}
.lq{font-size:17px;font-weight:600;line-height:1.5;margin:6px 0 14px}
.lopts{display:flex;flex-direction:column;gap:12px}
.lopt{display:flex;gap:10px;align-items:flex-start;padding:14px 14px;background:var(--card);border:1px solid var(--line);
  border-radius:14px;color:var(--fg,#e8eaed);font-size:15px;line-height:1.45;text-align:left;font-family:inherit;cursor:pointer}
.lopt .llet{flex:none;width:26px;height:26px;border-radius:8px;background:var(--card2,#1b1f27);display:flex;
  align-items:center;justify-content:center;font-weight:700;font-size:13px;color:var(--accent)}
.lopt.ok{border-color:#1f8b4c;background:#10241a}
.lopt.ok .llet{background:#1f8b4c;color:#fff}
.lopt.bad{border-color:#a33;background:#2a1416}
.lopt.bad .llet{background:#a33;color:#fff}
.lres{margin-top:14px;padding:14px;border-radius:14px;background:var(--card2,#1b1f27);border:1px solid var(--line);
  font-size:14px;line-height:1.6;display:none}
.lres.on{display:block}
.lres .lr{font-weight:700;margin-bottom:8px}
.lres .lr.g{color:#5fd08a}
.lres .lr.r{color:#ff8a8a}
.lres .ltxt{color:var(--muted,#9aa4b2);font-size:13px;margin-top:6px}
.lnav{display:flex;gap:10px;margin-top:16px}
.lnav button{flex:1;min-height:52px;border-radius:14px;border:1px solid var(--line);background:var(--card);
  color:var(--fg,#e8eaed);font-size:15px;font-family:inherit;cursor:pointer}
.lnav button.primary{background:#2f6fd0;border-color:#2f6fd0;color:#fff;font-weight:700}
"""
rep("</style>", CSS + "</style>", "css")

# ---------- 9. listening JS ----------
JS = r"""
/* ================= 听力部分 ================= */
const LTOPIC = {system:'系统', procedure:'程序', document:'文档', safety:'安全', tool:'工具', structure:'结构'};
let lAudio = null;
let lcur = null;

function lStats(){
  let done = 0, correct = 0;
  for(const k in st.lres){ done++; if(st.lres[k] === 1) correct++; }
  return {done: done, correct: correct, wrong: done - correct, rate: done ? Math.round(correct * 100 / done) : 0};
}
function lItem(id){ for(let i=0;i<LN;i++){ if(LISTEN[i].id === id) return LISTEN[i]; } return null; }
function lAudioSrc(it){ return 'audio/L' + String(it.id).padStart(3, '0') + '.mp3'; }
function lTopicOf(it){ return LTOPIC[it.topic] || '听力'; }

function resetLMode(mode){
  if(mode === 'lseq'){ st.lpos = 0; }
  else if(mode === 'lrand'){ st.lrandCur = null; st.lrandHist = []; }
  else if(mode === 'lwrong'){ for(const k in st.lres){ if(st.lres[k] === 0) delete st.lres[k]; } }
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
  $('#hsub').textContent = LN + ' 段';
  $('#prog').style.width = (l.done * 100 / LN).toFixed(1) + '%';
  $('#main').innerHTML = `
  <div class="menu">
    <h1>听力练习</h1>
    <div class="sub">${LN} 段维修英语 · 已听 ${l.done} · 正确率 ${l.rate}%</div>
    <div class="statrow">
      <div class="stat"><b>${l.done}</b><span>已听</span></div>
      <div class="stat"><b>${l.rate}%</b><span>正确率</span></div>
      <div class="stat"><b>${l.wrong}</b><span>错题</span></div>
    </div>
    <button class="mbtn" data-act="lseq">
      <span class="ic">▶</span>
      <span class="t">顺序听力<small>从第 ${Math.min((st.lpos||0)+1, LN)} 段继续 · 可跳题</small></span>
      <span class="r">${l.done}/${LN}</span>
    </button>
    <button class="mbtn" data-act="lrand">
      <span class="ic">🎲</span>
      <span class="t">随机听力<small>下一段随机抽，做完看结果</small></span>
      <span class="r">↻</span>
    </button>
    <button class="mbtn ${l.wrong?'':'dim'}" data-act="lwrong">
      <span class="ic">✗</span>
      <span class="t">听力错题本<small>只听做错的段，做对后自动移出</small></span>
      <span class="r">${l.wrong} 段</span>
    </button>
    <button class="mbtn ${favN?'':'dim'}" data-act="lfav">
      <span class="ic">★</span>
      <span class="t">听力收藏本<small>听到重点段落点 ★ 收藏</small></span>
      <span class="r">${favN} 段</span>
    </button>
    <div class="hint">每题一段英语（10 秒左右），可重复播放、0.75 倍慢速；答完显示原文与中文。</div>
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
    const w = [];
    for(const k in st.lres){ if(st.lres[k] === 0) w.push(Number(k)); }
    w.sort((a,b)=>a-b);
    if(!w.length){ alert('还没有听力错题'); return; }
    lcur = {list: w, idx: 0, kind: 'lwrong'};
    renderLQuiz('lwrong');
  } else if(mode === 'lfav'){
    const f = Object.keys(st.lfav || {}).map(Number).sort((a,b)=>a-b);
    if(!f.length){ alert('还没有收藏的听力'); return; }
    lcur = {list: f, idx: 0, kind: 'lfav'};
    renderLQuiz('lfav');
  }
}

function lNextId(mode, it){
  if(mode === 'lseq'){ const i = Math.min((st.lpos || 0) + 1, LN - 1); st.lpos = i; save(); return LISTEN[i].id; }
  if(mode === 'lrand'){
    st.lrandHist = st.lrandHist || [];
    let cand = LISTEN.filter(x=>x.id !== it.id);
    const fresh = cand.filter(x=>st.lres[x.id] === undefined);
    const arr = fresh.length ? fresh : cand;
    const nx = arr[Math.floor(Math.random() * arr.length)];
    st.lrandHist.push(it.id);
    if(st.lrandHist.length > 200) st.lrandHist.shift();
    st.lrandCur = nx.id; save();
    return nx.id;
  }
  if(lcur && lcur.list.length){
    let idx = lcur.idx + 1;
    if(idx >= lcur.list.length){ alert('这是最后一段了'); return it.id; }
    lcur.idx = idx;
    return lcur.list[idx];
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
    if(idx < 0){ alert('已经是第一段了'); return it.id; }
    lcur.idx = idx;
    return lcur.list[idx];
  }
  return it.id;
}

function renderLQuiz(mode){
  view = 'lquiz'; curSect = 'l';
  pushView();
  if(lAudio){ try{ lAudio.pause(); }catch(e){} lAudio = null; }
  let it = null, posText = '';
  if(mode === 'lseq'){
    let i = Math.min(st.lpos || 0, LN - 1); if(i < 0) i = 0;
    it = LISTEN[i]; posText = (i + 1) + '/' + LN;
  } else if(mode === 'lrand'){
    it = lItem(st.lrandCur) || LISTEN[0];
    posText = '已听 ' + lStats().done + '/' + LN;
  } else if(lcur && lcur.list.length){
    it = lItem(lcur.list[lcur.idx]) || LISTEN[0];
    posText = (lcur.idx + 1) + '/' + lcur.list.length;
  } else { renderLMenu(); return; }
  const titles = {lseq:'顺序听力', lrand:'随机听力', lwrong:'听力错题本', lfav:'听力收藏本'};
  $('#back').style.display = '';
  $('#back').onclick = ()=> goUp();
  $('#title').textContent = titles[mode] || '听力练习';
  $('#hsub').textContent = posText + ' · ' + lTopicOf(it);
  $('#prog').style.width = (lStats().done * 100 / LN).toFixed(1) + '%';

  const ans = st.lres[it.id];
  const done = ans !== undefined;
  const fav = !!(st.lfav && st.lfav[it.id]);
  const optsHtml = it.opts.map((o, i)=>
    '<button class="lopt' + (done && i === it.ans ? ' ok' : (done && i === ans ? ' bad' : '')) + '" data-lopt="' + i + '">' +
    '<span class="llet">' + letters[i] + '</span><span>' + esc(o) + '</span></button>').join('');
  const resHtml = done ? ('<div class="lres on"><div class="lr ' + (ans === 1 ? 'g' : 'r') + '">' +
      (ans === 1 ? '✓ 答对了' : '✗ 答错了，正确答案是 ' + letters[it.ans]) + '</div>' +
      '<div><b>原文：</b>' + esc(it.script) + '</div>' +
      '<div class="ltxt"><b>中文：</b>' + esc(it.zh) + '</div>' +
      '<div class="ltxt"><b>问题：</b>' + esc(it.q) + ' / ' + esc(it.zhq || '') + '</div></div>') : '';

  $('#main').innerHTML = `
  <div class="lcard">
    <div class="lhead"><span class="tag">${lTopicOf(it)}</span>
      <span class="lheadr">${done ? (ans === 1 ? '✓ 已答对' : '✗ 已答错') : '未作答'}</span></div>
    <audio id="laud" preload="none"></audio>
    <button class="lplay" id="lplay">▶ 播放录音</button>
    <div class="lrow">
      <button class="lbtn ${st.lslow?'on':''}" id="lslow">0.75x 慢速</button>
      <button class="lbtn" id="lreveal">看原文</button>
      <button class="lbtn ${fav?'on':''}" id="lfavb">${fav?'★ 已收藏':'☆ 收藏'}</button>
    </div>
    <div class="lq">${esc(it.q)}</div>
    <div class="lopts" id="lopts">${optsHtml}</div>
    ${resHtml}
    <div class="lnav">
      <button id="lprev">上一段</button>
      <button class="primary" id="lnext">下一段</button>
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
    $('#lslow').textContent = (st.lslow ? '0.75x 慢速' : '0.75x 慢速') + (st.lslow ? ' · 开' : '');
    if(st.lslow) $('#lslow').textContent = '0.75x 慢速 · 开';
  });
  $('#lreveal').addEventListener('click', ()=>{
    const box = document.querySelector('.lres');
    if(box){ box.classList.add('on'); }
    else {
      const d = document.createElement('div');
      d.className = 'lres on';
      d.innerHTML = '<div class="ltxt"><b>原文：</b>' + esc(it.script) + '</div><div class="ltxt"><b>中文：</b>' + esc(it.zh) + '</div>';
      document.querySelector('.lopts').after(d);
    }
  });
  $('#lfavb').addEventListener('click', ()=>{
    if(st.lfav[it.id]) delete st.lfav[it.id]; else st.lfav[it.id] = 1;
    save(); renderLQuiz(mode);
  });
  $('#main').querySelectorAll('[data-lopt]').forEach(b=>{
    b.addEventListener('click', ()=>{
      if(st.lres[it.id] !== undefined) return;
      const i = Number(b.dataset.lopt);
      st.lres[it.id] = (i === it.ans) ? 1 : 0;
      if(mode === 'lwrong' && st.lres[it.id] === 1 && lcur){ /* 做对后移出错题本 */ }
      save();
      renderLQuiz(mode);
    });
  });
  $('#lnext').addEventListener('click', ()=>{
    const nx = lNextId(mode, it);
    if(nx === it.id && (mode === 'lwrong' || mode === 'lfav')) return;
    renderLQuiz(mode);
  });
  $('#lprev').addEventListener('click', ()=>{
    const pv = lPrevId(mode, it);
    if(pv === it.id) return;
    renderLQuiz(mode);
  });
  if($('#jumpLGo')) $('#jumpLGo').addEventListener('click', ()=>{
    const n = parseInt($('#jumpL').value, 10);
    if(!n || n < 1 || n > LN){ alert('请输入 1 - ' + LN); return; }
    st.lpos = n - 1; save(); renderLQuiz('lseq');
  });
}
"""

rep("window.addEventListener('popstate', ()=>{ histPushed = false; parentView(); });",
    JS + "\nwindow.addEventListener('popstate', ()=>{ histPushed = false; parentView(); });",
    "listening js")

io.open(P, "w", encoding="utf-8").write(s)
print("OK bytes", len(s.encode("utf-8")))

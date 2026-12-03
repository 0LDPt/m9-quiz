# -*- coding: utf-8 -*-
"""v2.9: 模考听力情景对话同屏整段作答；隐藏场景说明；隐藏比例说明"""
import io, re, sys

P = r'D:\DeepSeek\caucm9\quiz_template.html'
s = io.open(P, encoding='utf-8').read()
orig = s
ok = []

# ---------- 1. CSS ----------
css_old = ".dqq{padding:10px 0 4px;border-top:1px solid #232a33;margin-top:8px}"
css_new = (".dqq{padding:10px 0 4px;border-top:1px solid #232a33;margin-top:8px}\n"
           ".dqq.curq{background:#101a28;border-radius:12px;padding:10px 10px 6px;margin-left:-10px;margin-right:-10px}\n"
           ".dqhead{display:flex;align-items:flex-start;gap:4px;font-size:15px;font-weight:600;line-height:1.45;margin-bottom:8px}")
if css_old in s:
    s = s.replace(css_old, css_new, 1); ok.append('css')

# ---------- 2. examSideHtml 计数加 id ----------
o = "'<div class=\"exsect\"><b>阅读 · ' + e.paper.length + ' 题</b><span>' + rDone + '/' + e.paper.length + '</span></div>'"
n = "'<div class=\"exsect\"><b>阅读 · ' + e.paper.length + ' 题</b><span id=\"exRdone\">' + rDone + '/' + e.paper.length + '</span></div>'"
if o in s:
    s = s.replace(o, n, 1); ok.append('sideR')
o = "'<div class=\"exsect\"><b>听力 · ' + e.li.length + ' 题</b><span>' + lDone + '/' + e.li.length + '</span></div>'"
n = "'<div class=\"exsect\"><b>听力 · ' + e.li.length + ' 题</b><span id=\"exLdone\">' + lDone + '/' + e.li.length + '</span></div>'"
if o in s:
    s = s.replace(o, n, 1); ok.append('sideL')

# ---------- 3. 辅助函数（插在 examSideHtml 之后） ----------
anchor = "function examSideHtml(e){"
idx = s.find(anchor)
if idx < 0:
    sys.exit('examSideHtml not found')
end = s.find("\n}\n", idx) + 3
helpers = r'''
/* v2.9：一段情景对话在听力题号里是连续区间，答题时整段同屏 */
function examDlgRange(e, idx){
  const id = e.li[idx].id;
  let a = idx, b = idx;
  while(a - 1 >= 0 && e.li[a - 1].id === id) a--;
  while(b + 1 < e.li.length && e.li[b + 1].id === id) b++;
  return [a, b];
}
function bindExamJumps(){
  const e = examNormalize();
  if(!e) return;
  $('#exSide').querySelectorAll('[data-jumpr]').forEach(b=>{
    b.addEventListener('click', ()=>{ e.stage = 'read'; e.idx = Number(b.dataset.jumpr); save(); renderExamQuiz(); });
  });
  $('#exSide').querySelectorAll('[data-jumpl]').forEach(b=>{
    b.addEventListener('click', ()=>{ e.stage = 'listen'; e.idx = Number(b.dataset.jumpl); save(); renderExamQuiz(); });
  });
}
'''
s = s[:end] + helpers + s[end:]
ok.append('helpers')

# ---------- 4. 替换 renderExamQuiz ----------
start = s.find("function renderExamQuiz(){")
stop = s.find("function examToListening(auto){")
if start < 0 or stop < 0:
    sys.exit('renderExamQuiz bounds not found')

newfn = r'''function renderExamQuiz(){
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

  let body = '', grp = null, posLabel = String(e.idx + 1);
  const playOnce = '考试时录音只播 1 次，不能重听、不能调慢速。';

  if(isRead){
    const n = e.paper[e.idx];
    const it = byIndex(n);
    const cat = qcat(n);
    const picked = (e.rAns[n] === undefined) ? -1 : e.rAns[n];
    body = `
      <div class="qmeta"><span class="tag">${DIRLABEL[cat] || '单选题'}</span><span>第 ${n} 题</span>
        ${marked ? '<span class="tag" style="color:#ffcf6b">★ 已标记</span>' : ''}</div>
      <div class="qtextrow"><div class="qtext">${esc(it.q)}</div></div>
      <div id="opts">${it.o.map((t, i)=>'<button class="opt' + (i === picked ? ' sel' : '') + '" data-exopt="' + i + '"><span class="k">' + letters[i] + '</span><span style="flex:1">' + esc(t) + '</span></button>').join('')}</div>`;
  } else {
    const entry = e.li[e.idx];
    const it = lItem(entry.id);
    if(!it) return renderExamMenu();
    const qs = lQs(it);
    if(lIsDlg(it)){
      const rng = examDlgRange(e, e.idx);
      grp = {it: it, qs: qs, a: rng[0], b: rng[1]};
      posLabel = (rng[0] + 1) + '–' + (rng[1] + 1);
      const doneC = qs.filter((q, j)=>e.lAns[examLKey(it.id, j)] !== undefined).length;
      body = `
        <div class="lcard">
          <div class="lhead"><span class="tag">情景对话</span>
            <span class="lheadr" id="grpStat">第 ${rng[0] + 1}–${rng[1] + 1} 题 · 已答 ${doneC}/${rng[1] - rng[0] + 1}</span></div>
          ${marked ? '<div class="ltxt" style="color:#ffcf6b;margin-bottom:8px">★ 已标记</div>' : ''}
          <audio id="laud" preload="none"></audio>
          <button class="lplay" id="lplay">▶ 播放录音</button>
          ${qs.map((qOb, qi)=>{
            const k = examLKey(it.id, qi);
            const picked = (e.lAns[k] === undefined) ? -1 : e.lAns[k];
            const cur = (rng[0] + qi) === e.idx;
            return `<div class="dqq${cur ? ' curq' : ''}" id="dq${qi}">
              <div class="dqhead"><span class="lqno">${rng[0] + qi + 1}</span><span>${esc(qOb.q)}</span></div>
              <div class="lopts">${qOb.opts.map((o, i)=>'<button class="lopt' + (i === picked ? ' sel' : '') + '" data-dlq="' + qi + '" data-lopt="' + i + '"><span class="llet">' + letters[i] + '</span><span>' + esc(o) + '</span></button>').join('')}</div>
            </div>`;
          }).join('')}
          <div class="ltxt" style="margin-top:8px">${playOnce}</div>
        </div>`;
    } else {
      const qObj = qs[entry.qi] || qs[0];
      const picked = (e.lAns[key] === undefined) ? -1 : e.lAns[key];
      body = `
        <div class="lcard">
          <div class="lhead"><span class="tag">${lTopicOf(it)}</span>
            <span class="lheadr">${picked >= 0 ? '已选 ' + letters[picked] : '未作答'}</span></div>
          ${marked ? '<div class="ltxt" style="color:#ffcf6b;margin-bottom:8px">★ 已标记</div>' : ''}
          <audio id="laud" preload="none"></audio>
          <button class="lplay" id="lplay">▶ 播放录音</button>
          <div class="lq">${esc(qObj.q)}</div>
          <div class="lopts" id="lopts">${qObj.opts.map((o, i)=>'<button class="lopt' + (i === picked ? ' sel' : '') + '" data-lopt="' + i + '"><span class="llet">' + letters[i] + '</span><span>' + esc(o) + '</span></button>').join('')}</div>
          <div class="ltxt" style="margin-top:8px">${playOnce}</div>
        </div>`;
    }
  }

  $('#back').style.display = '';
  $('#back').onclick = ()=> goUp();
  $('#title').textContent = isRead ? '模考 · 阅读' : '模考 · 听力';
  $('#hsub').textContent = posLabel + '/' + total + ' · 已答 ' + answered;
  $('#prog').style.width = ((e.idx + 1) * 100 / total).toFixed(1) + '%';

  $('#main').innerHTML = `
    <div class="exbar">
      <span>${isRead ? '综合阅读' : '听力'} · 第 <b>${posLabel}</b> / ${total} 题 · 已答 <b id="exDone">${answered}</b></span>
      <span class="exbarright">
        <button class="exsw" id="exSwitch">${isRead ? '听力 →' : '← 阅读'}</button>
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
          <button class="danger" id="exSubmit">交卷 · 出成绩（两部分一起交）</button>
        </div>
      </div>
      <aside class="exside" id="exSide">${examSideHtml(e)}</aside>
    </div>`;

  examStartTimer();

  $('#exMark').addEventListener('click', ()=>{
    if(e.mark[key]) delete e.mark[key]; else e.mark[key] = 1;
    save(); renderExamQuiz();
  });

  bindExamJumps();

  if(isRead){
    $('#main').querySelectorAll('[data-exopt]').forEach(b=>{
      b.addEventListener('click', ()=>{
        e.rAns[e.paper[e.idx]] = Number(b.dataset.exopt);
        save(); renderExamQuiz();
      });
    });
  } else {
    const audio = $('#laud');
    const playKey = grp ? examLKey(grp.it.id, 0) : key;
    const playIt = grp ? grp.it : lItem(e.li[e.idx].id);
    const played = !!e.played[playKey];
    const setBtn = (txt)=>{ const b = $('#lplay'); if(b) b.textContent = txt; };
    const lockBtn = ()=>{ const b = $('#lplay'); if(b){ b.textContent = '已播放（不可重听）'; b.disabled = true; } };
    const play = ()=>{
      if(!audio.src){ audio.src = lAudioSrc(playIt); }
      audio.playbackRate = 1;
      try{ audio.currentTime = 0; }catch(err){}
      const pr = audio.play();
      if(pr && pr.catch) pr.catch(()=> setBtn('▶ 播放录音'));
    };
    audio.addEventListener('play', ()=> setBtn('■ 暂停'));
    audio.addEventListener('pause', ()=>{ if(!audio.ended) setBtn('▶ 继续播放'); });
    audio.addEventListener('ended', lockBtn);
    if(played) lockBtn();
    $('#lplay').addEventListener('click', ()=>{
      stopSpeak();
      if(e.played[playKey] && !audio.src){ lockBtn(); return; }
      if(!audio.paused){ audio.pause(); return; }
      if(!audio.src){ e.played[playKey] = 1; save(); play(); return; }
      if(audio.ended){ lockBtn(); return; }
      audio.play();
    });
    if(grp){
      $('#main').querySelectorAll('[data-dlq]').forEach(b=>{
        b.addEventListener('click', ()=>{
          const qi = Number(b.dataset.dlq);
          const k2 = examLKey(grp.it.id, qi);
          e.lAns[k2] = Number(b.dataset.lopt); save();
          const box = $('#dq' + qi);
          if(box) box.querySelectorAll('[data-lopt]').forEach(o=>o.classList.toggle('sel', Number(o.dataset.lopt) === e.lAns[k2]));
          const dn = grp.qs.filter((q, j)=>e.lAns[examLKey(grp.it.id, j)] !== undefined).length;
          const st2 = $('#grpStat');
          if(st2) st2.textContent = '第 ' + posLabel + ' 题 · 已答 ' + dn + '/' + (grp.b - grp.a + 1);
          const lDone = e.li.filter(x=>e.lAns[examLKey(x.id, x.qi)] !== undefined).length;
          const dnEl = $('#exDone'); if(dnEl) dnEl.textContent = lDone;
          $('#hsub').textContent = posLabel + '/' + total + ' · 已答 ' + lDone;
          const cell = $('#exSide').querySelector('[data-jumpl="' + (grp.a + qi) + '"]');
          if(cell) cell.classList.add('on');
          const ldEl = $('#exLdone'); if(ldEl) ldEl.textContent = lDone + '/' + e.li.length;
        });
      });
    } else {
      $('#main').querySelectorAll('[data-lopt]').forEach(b=>{
        b.addEventListener('click', ()=>{
          e.lAns[key] = Number(b.dataset.lopt);
          save(); renderExamQuiz();
        });
      });
    }
  }

  $('#exPrev').addEventListener('click', ()=>{
    if(e.idx <= 0) return;
    if(!isRead){
      const it0 = lItem(e.li[e.idx].id);
      if(it0 && lIsDlg(it0)){
        const rng = examDlgRange(e, e.idx);
        if(rng[0] <= 0) return;
        e.idx = rng[0] - 1; save(); renderExamQuiz(); return;
      }
    }
    e.idx--; save(); renderExamQuiz();
  });
  $('#exNext').addEventListener('click', ()=>{
    if(e.idx >= total - 1) return;
    if(!isRead){
      const it0 = lItem(e.li[e.idx].id);
      if(it0 && lIsDlg(it0)){
        const rng = examDlgRange(e, e.idx);
        if(rng[1] >= total - 1) return;
        e.idx = rng[1] + 1; save(); renderExamQuiz(); return;
      }
    }
    e.idx++; save(); renderExamQuiz();
  });
  $('#exSwitch').addEventListener('click', ()=>{
    e.stage = isRead ? 'listen' : 'read';
    e.idx = 0; save(); stopSpeak(); renderExamQuiz();
  });
  $('#exSubmit').addEventListener('click', ()=>{
    const un = e.paper.filter(n=>e.rAns[n] === undefined).length +
               e.li.filter(x=>e.lAns[examLKey(x.id, x.qi)] === undefined).length;
    const go = ()=> examGrade(false);
    if(un) askConfirm('还有 ' + un + ' 题未答，确定交卷出成绩？', go); else go();
  });
}

'''
s = s[:start] + newfn + s[stop:]
ok.append('renderExamQuiz')

# ---------- 5. 删掉卷面说明里的比例行 ----------
ratio = '        听力 25 题里情景对话约占一半（12–14 题，一段录音连着出 2–3 题），其余是单句听力。<br>\n'
if ratio in s:
    s = s.replace(ratio, '', 1); ok.append('menu-ratio')
else:
    ok.append('menu-ratio-MISS')

io.open(P, 'w', encoding='utf-8').write(s)
print('patched:', ','.join(ok), 'len', len(orig), '->', len(s))

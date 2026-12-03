import io, sys

p = r'D:\DeepSeek\caucm9\quiz_template.html'
s = io.open(p, encoding='utf-8').read()
orig = s


def rep(old, new, tag):
    global s
    if old not in s:
        print('MISS', tag)
        return False
    s = s.replace(old, new, 1)
    print('OK', tag)
    return True


# 1) examBlank 增加 played
rep("""  return {paper: [], li: [], rAns: {}, lAns: {}, mark: {}, idx: 0, stage: 'read',
          rDeadline: 0, lDeadline: 0, rUsed: 0, lUsed: 0, result: null, createdAt: 0};""",
    """  return {paper: [], li: [], rAns: {}, lAns: {}, mark: {}, played: {}, idx: 0, stage: 'read',
          rDeadline: 0, lDeadline: 0, rUsed: 0, lUsed: 0, result: null, createdAt: 0};""",
    'blank.played')

# 2) examNormalize 兜底 played + 两个 deadline
rep("""  if(!e.mark || typeof e.mark !== 'object') e.mark = {};
  return e;""",
    """  if(!e.mark || typeof e.mark !== 'object') e.mark = {};
  if(!e.played || typeof e.played !== 'object') e.played = {};
  if(!e.rDeadline) e.rDeadline = Date.now() + EXAM_R_MIN * 60 * 1000;
  if(!e.lDeadline) e.lDeadline = Date.now() + EXAM_L_MIN * 60 * 1000;
  return e;""",
    'normalize.played')

# 3) examBuild 两个 deadline 一起起算
rep("""  e.rDeadline = Date.now() + EXAM_R_MIN * 60 * 1000;
  e.stage = 'read'; e.idx = 0; e.mark = {};""",
    """  e.rDeadline = Date.now() + EXAM_R_MIN * 60 * 1000;
  e.lDeadline = Date.now() + EXAM_L_MIN * 60 * 1000;
  e.stage = 'read'; e.idx = 0; e.mark = {}; e.played = {};""",
    'build.deadlines')

# 4) 题号卡：两边都可点
rep("""    return '<button class="excell' + (answered ? ' on' : '') + (cur ? ' cur' : '') + (mk ? ' mk' : '') +
      (isRead ? '' : ' dis') + '" data-jumpr="' + i + '">' + (i + 1) + '</button>';""",
    """    return '<button class="excell' + (answered ? ' on' : '') + (cur ? ' cur' : '') + (mk ? ' mk' : '') +
      '" data-jumpr="' + i + '">' + (i + 1) + '</button>';""",
    'side.jumpr')

rep("""    return '<button class="excell' + (answered ? ' on' : '') + (cur ? ' cur' : '') + (mk ? ' mk' : '') +
      (isRead ? ' dis' : '') + '" data-jumpl="' + i + '">' + (i + 1) + '</button>';""",
    """    return '<button class="excell' + (answered ? ' on' : '') + (cur ? ' cur' : '') + (mk ? ' mk' : '') +
      '" data-jumpl="' + i + '">' + (i + 1) + '</button>';""",
    'side.jumpl')

rep("""    '<div class="hint" style="margin-top:6px">点题号直接跳转；★ 是你标记的题。</div>';""",
    """    '<div class="hint" style="margin-top:6px">点题号直接跳转，阅读 / 听力随时切换；★ 是你标记的题。</div>';""",
    'side.hint')

# 5) 题号卡点击：自由切换
rep("""  $('#exSide').querySelectorAll('[data-jumpr]').forEach(b=>{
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
  });""",
    """  $('#exSide').querySelectorAll('[data-jumpr]').forEach(b=>{
    b.addEventListener('click', ()=>{
      e.stage = 'read'; e.idx = Number(b.dataset.jumpr); save(); renderExamQuiz();
    });
  });
  $('#exSide').querySelectorAll('[data-jumpl]').forEach(b=>{
    b.addEventListener('click', ()=>{
      e.stage = 'listen'; e.idx = Number(b.dataset.jumpl); save(); renderExamQuiz();
    });
  });""",
    'side.click')

# 6) 听力正文：去掉“重听”，只播一次
rep("""        <audio id="laud" preload="none"></audio>
        <button class="lplay" id="lplay">▶ 播放录音</button>
        <div class="lrow"><button class="lbtn" id="lreveal">重听</button></div>""",
    """        <audio id="laud" preload="none"></audio>
        <button class="lplay" id="lplay">▶ 播放录音</button>""",
    'body.noReplay')

rep("""        <div class="ltxt" style="margin-top:8px">考试时录音只播有限的次数，这里可以反复听练耳朵。</div>""",
    """        <div class="ltxt" style="margin-top:8px">考试时录音只播 1 次，不能重听、不能调慢速。</div>""",
    'body.hint')

# 7) 音频逻辑：播一次后锁住
rep("""    const audio = $('#laud');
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
    $('#lreveal').addEventListener('click', ()=>{ try{ audio.currentTime = 0; }catch(err){} if(audio.paused) play(); });""",
    """    const audio = $('#laud');
    const played = !!e.played[key];
    const setBtn = (txt)=>{ const b = $('#lplay'); if(b) b.textContent = txt; };
    const lockBtn = ()=>{ const b = $('#lplay'); if(b){ b.textContent = '已播放（不可重听）'; b.disabled = true; } };
    const play = ()=>{
      if(!audio.src){ audio.src = lAudioSrc(lItem(e.li[e.idx].id)); }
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
      if(e.played[key] && !audio.src){ lockBtn(); return; }
      if(!audio.paused){ audio.pause(); return; }
      if(!audio.src){ e.played[key] = 1; save(); play(); return; }
      if(audio.ended){ lockBtn(); return; }
      audio.play();
    });""",
    'audio.once')

# 8) exbar 增加「切换部分」按钮
rep("""      <span class="exbarright">
        <button class="exstar ${marked ? 'on' : ''}" id="exMark">${marked ? '★ 已标记' : '☆ 标记'}</button>""",
    """      <span class="exbarright">
        <button class="exsw" id="exSwitch">${isRead ? '听力 →' : '← 阅读'}</button>
        <button class="exstar ${marked ? 'on' : ''}" id="exMark">${marked ? '★ 已标记' : '☆ 标记'}</button>""",
    'bar.switch')

# 9) 交卷按钮改成两部分一起交
rep("""          <button class="danger" id="exSubmit">${isRead ? '交卷 · 进入听力' : '交卷 · 出成绩'}</button>""",
    """          <button class="danger" id="exSubmit">交卷 · 出成绩（两部分一起交）</button>""",
    'submit.label')

# 10) 上一题/下一题的末题行为：不再强制交卷
rep("""  $('#exNext').addEventListener('click', ()=>{
    if(e.idx >= total - 1){
      askConfirm('已经是最后一题，交卷吗？', ()=> isRead ? examToListening(false) : examSubmitListen());
      return;
    }
    e.idx++; save(); renderExamQuiz();
  });
  $('#exSubmit').addEventListener('click', ()=>{
    if(isRead) examToListening(false); else examSubmitListen();
  });""",
    """  $('#exNext').addEventListener('click', ()=>{
    if(e.idx >= total - 1) return;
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
  });""",
    'submit.handler')

# 11) 计时到点：本部分结束就切到另一部分，两部分都结束才自动交卷
rep("""    if(left <= 0){
      examStopTimer();
      if(e.stage === 'read') examToListening(true);
      else if(e.stage === 'listen') examGrade(true);
    }""",
    """    if(left <= 0 && view === 'exam'){
      const rLeft = Math.max(0, Math.round((e.rDeadline - Date.now()) / 1000));
      const lLeft = Math.max(0, Math.round((e.lDeadline - Date.now()) / 1000));
      if(rLeft <= 0 && lLeft <= 0){ examStopTimer(); examGrade(true); return; }
      if(e.stage === 'read' && lLeft > 0){ e.stage = 'listen'; e.idx = 0; save(); renderExamQuiz(); }
      else if(e.stage === 'listen' && rLeft > 0){ e.stage = 'read'; e.idx = 0; save(); renderExamQuiz(); }
    }""",
    'timer.free')

# 12) 菜单说明改成自由切换
rep("""        阅读部分不出语音，听力部分只有录音（不能调慢速）。<br>
        答题时可以点右侧题号直接跳转，也可点 ☆ 标记题号，最后回看。<br>""",
    """        阅读部分不出语音；听力只有录音，只播 1 次（不能重听、不能调慢速）。<br>
        两部分可随时切换（顶部「听力 → / ← 阅读」或右侧题号），随时可以两部分一起交卷。<br>
        点右侧题号直接跳转，也可点 ☆ 标记题号，最后回看。<br>""",
    'menu.exrule')

# 13) 菜单里的实时提示：显示两部分剩余
rep("""      <span class="t">继续上次模考<small>${e.stage === 'read' ? '阅读部分' : '听力部分'} · 剩余 ${fmtTime(left)} · 已答 ${e.stage === 'read' ? Object.keys(e.rAns).length + '/' + e.paper.length : Object.keys(e.lAns).length + '/' + e.li.length}</small></span>""",
    """      <span class="t">继续上次模考<small>${e.stage === 'read' ? '阅读' : '听力'} · 剩余 ${fmtTime(left)} · 阅读已答 ${Object.keys(e.rAns).length}/${e.paper.length} · 听力已答 ${Object.keys(e.lAns).length}/${e.li.length}</small></span>""",
    'menu.live')

# 14) CSS: 切换按钮
rep(""".exbar{""", """.exsw{background:#1b2531;border:1px solid #2b3a4a;border-radius:10px;color:#9fc4ff;font-size:13px;padding:6px 10px;margin-right:8px;cursor:pointer;font-family:inherit}
.exbar{""", 'css.switch')

io.open(p, 'w', encoding='utf-8').write(s)
print('template chars', len(orig), '->', len(s))

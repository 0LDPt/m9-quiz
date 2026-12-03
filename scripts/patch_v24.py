# -*- coding: utf-8 -*-
"""v2.4 补丁：
1) 模考听力去掉中文翻译（问题不再显示中文）；
2) 听力练习的情景对话整段一起做（一页显示该段全部小题），答完全部小题才显示对话原文与中文。
"""
import io, sys
B = r'D:\DeepSeek\caucm9\quiz_template.html'
s = io.open(B, encoding='utf-8').read()
orig = len(s)
ok = 0

# ---------- 1. CSS ----------
css_anchor = '.lcard{'
css_new = '''.dqq{padding:10px 0 4px;border-top:1px solid #232a33;margin-top:8px}
.dqq:first-of-type{border-top:none;margin-top:0}
.lqno{display:inline-block;min-width:20px;height:20px;line-height:20px;border-radius:6px;background:#243040;color:#9fc4ff;font-size:12px;text-align:center;margin-right:8px;font-weight:700}
.dqfb .lr{margin-top:8px}
'''
if css_new.split('\n')[0] not in s:
    s = s.replace(css_anchor, css_new + css_anchor, 1); ok += 1
    print('css ok')

# ---------- 2. 插入 renderLDlgQuiz ----------
func_anchor = 'function renderLQuiz(mode){'
new_func = '''/* v2.4 情景对话：整段一起做，一页显示全部小题，答完全部才显示原文 */
function renderLDlgQuiz(mode, it, posText){
  const qs = lQs(it);
  const keys = qs.map((q, i)=> lQKey(it, i));
  const total = qs.length;
  const fav = !!(st.lfav && st.lfav[it.id]);
  const titles = {lseq:'顺序听力', lrand:'随机听力', lwrong:'听力错题本', lfav:'听力收藏本'};
  const doneN = ()=> keys.filter(k=> st.lres[k] !== undefined).length;
  const allDone = ()=> doneN() === total;
  const stat = ()=> '已答 ' + doneN() + '/' + total;

  $('#back').style.display = '';
  $('#back').onclick = ()=> goUp();
  $('#title').textContent = titles[mode] || '听力练习';
  $('#hsub').textContent = posText + ' · 情景对话 · ' + doneN() + '/' + total + ' 题';
  $('#prog').style.width = (lStats().done * 100 / Math.max(1, lStats().total)).toFixed(1) + '%';

  let qHtml = '';
  qs.forEach((q, qi)=>{
    const key = keys[qi];
    const a = st.lres[key], picked = st.lpick[key], dn = a !== undefined;
    const opts = q.opts.map((o, i)=>
      '<button class="lopt' + (dn && i === q.ans ? ' ok' : (dn && i === picked ? ' bad' : '')) + '" data-dq="' + qi + '" data-lopt="' + i + '">' +
      '<span class="llet">' + letters[i] + '</span><span>' + esc(o) + '</span></button>').join('');
    qHtml += '<div class="dqq" id="dq' + qi + '"><div class="lq"><span class="lqno">' + (qi + 1) + '</span>' + esc(q.q) + '</div>' +
      '<div class="lopts">' + opts + '</div><div class="dqfb">' +
      (dn ? '<div class="lr ' + (a === 1 ? 'g' : 'r') + '">' + (a === 1 ? '✓ 答对了' : '✗ 答错了，正确答案是 ' + letters[q.ans]) + '</div>' : '') +
      '</div></div>';
  });

  const revHtml = allDone()
    ? '<div class="lres on" id="dlgRev"><div class="ltxt"><b>对话原文：</b>' + esc(it.script).replace(/\\n/g, '<br>') + '</div>' +
      '<div class="ltxt"><b>中文：</b>' + esc(it.zh).replace(/\\n/g, '<br>') + '</div></div>'
    : '<div class="ltxt" id="dlgRev" style="margin-top:10px">答完全部 ' + total + ' 题后，这里显示整段对话原文与中文。</div>';

  $('#main').innerHTML = `
  <div class="lcard">
    <div class="lhead"><span class="tag">情景对话</span><span class="lheadr" id="dqstat">${stat()}</span></div>
    <div class="ltxt" style="margin:-4px 0 10px">${esc(it.scene)} · 一段录音共 ${total} 题，全部答完后显示原文</div>
    <audio id="laud" preload="none"></audio>
    <button class="lplay" id="lplay">▶ 播放录音</button>
    <div class="lrow">
      <button class="lbtn ${st.lslow?'on':''}" id="lslow">0.75x 慢速</button>
      <button class="lbtn ${fav?'on':''}" id="lfavb">${fav?'★ 已收藏':'☆ 收藏'}</button>
    </div>
    ${qHtml}
    ${revHtml}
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
    $('#lslow').textContent = '0.75x 慢速' + (st.lslow ? ' · 开' : '');
  });
  $('#lfavb').addEventListener('click', ()=>{
    if(st.lfav[it.id]) delete st.lfav[it.id]; else st.lfav[it.id] = 1;
    save(); renderLQuiz(mode);
  });

  $('#main').querySelectorAll('[data-lopt]').forEach(b=>{
    b.addEventListener('click', ()=>{
      const qi = Number(b.dataset.dq);
      const i = Number(b.dataset.lopt);
      const key = keys[qi];
      if(st.lres[key] !== undefined) return;
      st.lres[key] = (i === qs[qi].ans) ? 1 : 0;
      st.lpick[key] = i;
      save();
      const wrap = document.getElementById('dq' + qi);
      if(wrap){
        const btns = wrap.querySelectorAll('.lopt');
        for(let j=0;j<btns.length;j++){
          if(j === qs[qi].ans) btns[j].classList.add('ok');
          if(j === i && i !== qs[qi].ans) btns[j].classList.add('bad');
        }
        const fb = wrap.querySelector('.dqfb');
        if(fb){
          const a = st.lres[key];
          fb.innerHTML = '<div class="lr ' + (a === 1 ? 'g' : 'r') + '">' + (a === 1 ? '✓ 答对了' : '✗ 答错了，正确答案是 ' + letters[qs[qi].ans]) + '</div>';
        }
      }
      const stEl = document.getElementById('dqstat'); if(stEl) stEl.textContent = stat();
      $('#hsub').textContent = posText + ' · 情景对话 · ' + doneN() + '/' + total + ' 题';
      $('#prog').style.width = (lStats().done * 100 / Math.max(1, lStats().total)).toFixed(1) + '%';
      const rv = document.getElementById('dlgRev');
      if(rv && allDone()){
        rv.className = 'lres on';
        rv.innerHTML = '<div class="ltxt"><b>对话原文：</b>' + esc(it.script).replace(/\\n/g, '<br>') + '</div>' +
          '<div class="ltxt"><b>中文：</b>' + esc(it.zh).replace(/\\n/g, '<br>') + '</div>';
      }
    });
  });

  $('#lnext').addEventListener('click', ()=>{
    const nx = lNextId(mode, it);
    if(nx === it.id && (mode === 'lwrong' || mode === 'lfav')) return;
    save(); renderLQuiz(mode);
  });
  $('#lprev').addEventListener('click', ()=>{
    const pv = lPrevId(mode, it);
    if(pv === it.id) return;
    st.lqi[pv] = 0;
    save(); renderLQuiz(mode);
  });
  if($('#jumpLGo')) $('#jumpLGo').addEventListener('click', ()=>{
    const n = parseInt($('#jumpL').value, 10);
    if(!n || n < 1 || n > LN){ alert('请输入 1 - ' + LN); return; }
    st.lpos = n - 1; save(); renderLQuiz('lseq');
  });
}

'''
if 'function renderLDlgQuiz' not in s:
    s = s.replace(func_anchor, new_func + func_anchor, 1); ok += 1
    print('func ok')

# ---------- 3. renderLQuiz 加对话分支 ----------
branch_old = "  } else { renderLMenu(); return; }\n\n  st.lqi = st.lqi || {};"
branch_new = "  } else { renderLMenu(); return; }\n\n  // v2.4：情景对话整段一起做（一页显示全部小题）\n  if(lIsDlg(it)) return renderLDlgQuiz(mode, it, posText);\n\n  st.lqi = st.lqi || {};"
if 'if(lIsDlg(it)) return renderLDlgQuiz' not in s:
    if branch_old in s:
        s = s.replace(branch_old, branch_new, 1); ok += 1; print('branch ok')
    else:
        print('branch MISS')

# ---------- 4. 模考听力去掉中文 ----------
zh_old = '<div class="lq">${esc(qObj.q)}${qObj.zhq ? \'<span class="ltxt">（\' + esc(qObj.zhq) + \'）</span>\' : \'\'}</div>'
zh_new = '<div class="lq">${esc(qObj.q)}</div>'
if zh_old in s:
    s = s.replace(zh_old, zh_new, 1); ok += 1; print('exam zh ok')
else:
    # 兜底：用更宽松的匹配
    import re
    m = re.search(r'<div class="lq">\$\{esc\(qObj\.q\)\}.*?</div>', s, re.S)
    if m:
        s = s[:m.start()] + zh_new + s[m.end():]; ok += 1; print('exam zh ok (regex)')
    else:
        print('exam zh MISS')

io.open(B, 'w', encoding='utf-8', newline='\n').write(s)
print('done', orig, '->', len(s), 'patches', ok)

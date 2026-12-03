import io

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


# 1) 选项渲染：未全部答完时只显示“已选”（不显示对错）；答完全部才标 ok/bad
rep("""  let qHtml = '';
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
  });""",
    """  let qHtml = '';
  const revealed = allDone();
  qs.forEach((q, qi)=>{
    const key = keys[qi];
    const a = st.lres[key], picked = st.lpick[key], dn = a !== undefined;
    const opts = q.opts.map((o, i)=>{
      let cls = '';
      if(revealed){ cls = (i === q.ans) ? ' ok' : (i === picked ? ' bad' : ''); }
      else if(dn && i === picked){ cls = ' sel'; }
      return '<button class="lopt' + cls + '" data-dq="' + qi + '" data-lopt="' + i + '">' +
        '<span class="llet">' + letters[i] + '</span><span>' + esc(o) + '</span></button>';
    }).join('');
    qHtml += '<div class="dqq" id="dq' + qi + '"><div class="lq"><span class="lqno">' + (qi + 1) + '</span>' + esc(q.q) + '</div>' +
      '<div class="lopts">' + opts + '</div><div class="dqfb">' +
      (revealed && dn ? '<div class="lr ' + (a === 1 ? 'g' : 'r') + '">' + (a === 1 ? '✓ 答对了' : '✗ 答错了，正确答案是 ' + letters[q.ans]) + '</div>' : '') +
      '</div></div>';
  });""",
    'render.neutral')

# 2) 点击处理：作答期间只记录选择、可改选；全部答完才揭晓对错 + 原文
rep("""  $('#main').querySelectorAll('[data-lopt]').forEach(b=>{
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
  });""",
    """  $('#main').querySelectorAll('[data-lopt]').forEach(b=>{
    b.addEventListener('click', ()=>{
      if(allDone()) return;   // 已揭晓，锁定
      const qi = Number(b.dataset.dq);
      const i = Number(b.dataset.lopt);
      const key = keys[qi];
      st.lres[key] = (i === qs[qi].ans) ? 1 : 0;
      st.lpick[key] = i;
      save();
      const wrap = document.getElementById('dq' + qi);
      if(wrap){
        // 作答期间只标“已选”，不显示对错；允许改选
        const btns = wrap.querySelectorAll('.lopt');
        for(let j=0;j<btns.length;j++){
          btns[j].classList.remove('sel', 'ok', 'bad');
          if(j === i) btns[j].classList.add('sel');
        }
        const fb = wrap.querySelector('.dqfb');
        if(fb) fb.innerHTML = '';
      }
      const stEl = document.getElementById('dqstat'); if(stEl) stEl.textContent = stat();
      $('#hsub').textContent = posText + ' · 情景对话 · ' + doneN() + '/' + total + ' 题';
      $('#prog').style.width = (lStats().done * 100 / Math.max(1, lStats().total)).toFixed(1) + '%';
      if(!allDone()) return;
      // ===== 揭晓：标对错 + 每题结果 + 原文/中文 =====
      qs.forEach((q, k)=>{
        const kk = keys[k], a = st.lres[kk], pk = st.lpick[kk];
        const w2 = document.getElementById('dq' + k);
        if(!w2) return;
        const btns = w2.querySelectorAll('.lopt');
        for(let j=0;j<btns.length;j++){
          btns[j].classList.remove('sel');
          if(j === q.ans) btns[j].classList.add('ok');
          else if(j === pk) btns[j].classList.add('bad');
        }
        const fb = w2.querySelector('.dqfb');
        if(fb && a !== undefined){
          fb.innerHTML = '<div class="lr ' + (a === 1 ? 'g' : 'r') + '">' + (a === 1 ? '✓ 答对了' : '✗ 答错了，正确答案是 ' + letters[q.ans]) + '</div>';
        }
      });
      const rv = document.getElementById('dlgRev');
      if(rv){
        const right = keys.filter(k=> st.lres[k] === 1).length;
        rv.className = 'lres on';
        rv.innerHTML = '<div class="lr" style="margin-bottom:8px">本轮结果：答对 ' + right + ' / ' + total + ' 题</div>' +
          '<div class="ltxt"><b>对话原文：</b>' + esc(it.script).replace(/\\n/g, '<br>') + '</div>' +
          '<div class="ltxt"><b>中文：</b>' + esc(it.zh).replace(/\\n/g, '<br>') + '</div>';
      }
    });
  });""",
    'click.neutral')

# 3) 说明文案：明确“作答时不显示对错”
rep("""    <div class="ltxt" style="margin:-4px 0 10px">${esc(it.scene)} · 一段录音共 ${total} 题，全部答完后显示原文</div>""",
    """    <div class="ltxt" style="margin:-4px 0 10px">${esc(it.scene)} · 一段录音共 ${total} 题，作答时不显示对错，全部答完后统一揭晓</div>""",
    'hint.reveal')

io.open(p, 'w', encoding='utf-8').write(s)
print('chars', len(orig), '->', len(s))

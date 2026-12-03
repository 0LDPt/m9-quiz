import json, os, sys, html

BASE = os.path.dirname(os.path.abspath(__file__))

def load_jsonl(name):
    out = {}
    p = os.path.join(BASE, name)
    if not os.path.exists(p):
        return out
    with open(p, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            out[int(rec['n'])] = rec
    return out

def main():
    qs = load_jsonl('questions.jsonl')
    qs.update(load_jsonl('missing.jsonl'))
    ans = load_jsonl('answers.jsonl')
    total = 0
    data = []
    with_ans = 0
    for n in range(1, 3521):
        rec = qs.get(n)
        if not rec:
            continue
        a = ans.get(n, {})
        options = [o[1] for o in zip(rec['options'][0::2], rec['options'][1::2])] if rec['options'] else []
        item = {
            'n': n,
            'q': rec['q'],
            'o': options,
            'a': (a.get('answer') or ''),
            'x': (a.get('analysis') or ''),
        }
        if item['a']:
            with_ans += 1
        data.append(item)
    total = len(data)
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':'))

    # 词汇数据（vocab2.json 含词性/中文/英文释义；没有就退回 vocab.json）
    v2_path = os.path.join(BASE, 'vocab2.json')
    vocab_path = os.path.join(BASE, 'vocab.json')
    vocab = []
    if os.path.exists(v2_path):
        v = json.load(open(v2_path, encoding='utf-8'))
        vocab = [x for x in (v.get('words') or []) + (v.get('phrases') or []) if x.get('zh')]
        vocab.sort(key=lambda x: -x.get('w', 0))
        vocab = vocab[:1800]
        for x in vocab:
            x['ex'] = [{'en': e['en'], 'cn': e['cn']} for e in (x.get('ex') or [])[:1]]
            x.pop('k', None)
    elif os.path.exists(vocab_path):
        v = json.load(open(vocab_path, encoding='utf-8'))
        vocab = [x for x in (v.get('words') or []) if x.get('zh')] + \
                [x for x in (v.get('phrases') or []) if x.get('zh')]
        vocab.sort(key=lambda x: -x.get('w', 0))
        vocab = vocab[:600]
        for x in vocab:
            x['ex'] = [{'en': e['en'], 'cn': e['cn']} for e in (x.get('ex') or [])[:1]]
            x.pop('k', None)
    vocab_payload = json.dumps(vocab, ensure_ascii=False, separators=(',', ':'))

    # 听力数据
    listen = []
    lp = os.path.join(BASE, 'listening_items.json')
    if os.path.exists(lp):
        listen = json.load(open(lp, encoding='utf-8'))
        for x in listen:
            x.pop('audio', None)
    dp = os.path.join(BASE, 'listening_dialogues.json')
    if os.path.exists(dp):
        dlg = json.load(open(dp, encoding='utf-8'))
        listen = listen + dlg
        print('LISTEN singles=%d dialogues=%d total=%d questions=%d' % (
            len(listen)-len(dlg), len(dlg), len(listen),
            sum(1 for x in listen for _ in ([x] if x.get('kind') != 'dialog' else x['qs']))))
    else:
        print('LISTEN total=%d' % len(listen))
    listen_payload = json.dumps(listen, ensure_ascii=False, separators=(',', ':'))

    with open(os.path.join(BASE, 'quiz_template.html'), 'r', encoding='utf-8') as f:
        tpl = f.read()
    out = tpl.replace('__DATA__', payload)
    out = out.replace('__TOTAL__', str(total))
    out = out.replace('__VOCAB__', vocab_payload)
    out = out.replace('__LISTEN__', listen_payload)
    with open(os.path.join(BASE, '刷题.html'), 'w', encoding='utf-8') as f:
        f.write(out)
    # quiz.html 始终与 刷题.html 同步（手机/Edge 测试与 APK 打包都用 quiz.html）
    import shutil
    shutil.copyfile(os.path.join(BASE, '刷题.html'), os.path.join(BASE, 'quiz.html'))
    print('TOTAL', total, 'WITH_ANS', with_ans, 'VOCAB', len(vocab), 'LISTEN', len(listen), 'SIZE', len(out))

if __name__ == '__main__':
    main()

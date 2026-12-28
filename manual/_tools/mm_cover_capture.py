# -*- coding: utf-8 -*-
"""MM-MANUAL v1.3 공통 캡처 — 「갑지(표지)」 절 그림 (2026-12-28). 각 매뉴얼 _tools 사본은 직접 고치지 말 것(72 원본 → inject.py --cover).
   usage: python -X utf8 mm_cover_capture.py <도구 index.html 폴더> <출력 폴더> [--tab "<A4 를 여는 JS>"]
   → cv1_cover(화면 · 공종색) · cv2_mono(출력 · 흑백) · cv3_toggle(선택칸 — data-toggle 도구만) .png + _marks_cover.json
   규격: 1440×900 · DSF 1.25 · 서비스워커 막음 · 날짜 2026-12-28 고정. 도구 폴더를 이 스크립트가 띄우는 로컬 서버(127.0.0.1)로 연다(외부 CDN 은 그대로 받음).
   갑지는 도구 영역 안의 첫 갑지를 복제해 화면 위 빈 틀(폭 695px = A4 본문 184mm)에 놓고 찍는다 — 도구마다 A4 미리보기 축소 · 탭이 달라도 같은 모양. 번호 표시는 왼쪽 여백(46px)에 둔다."""
import sys, os, json, glob, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright

FREEZE = "(()=>{const T=new Date(2026,11,28,10,0,0).getTime();const D=Date;class F extends D{constructor(...a){if(a.length)super(...a);else super(T);}static now(){return T;}}window.Date=F;window.alert=()=>{};window.confirm=()=>true;})();"
HIDE = '.mm-hdr{position:static!important}#toast,.toast,#pwa-banner,.pwa-banner,.install-banner,.mm-install{display:none!important}'
TABJS = "()=>{const t=[...document.querySelectorAll('button,[role=tab],.tab,.tab-btn,.nav-btn,a')].find(e=>/A4|계산서|산정서|보고서|결과서|출력/.test(e.textContent||'')&&!e.closest('.mm-save-ui,.mm-fab,#fab-group,.mm-cover-tg')&&e.getClientRects().length);if(t)t.click();}"
MARKS = [('.mmcv-mark', '공종 표시'), ('.mmcv-title', '제목'), ('.mmcv-proj', '공사명'), ('.mmcv-info', '정보 표(작성일 · 작성자 등)'), ('.mmcv-law', '근거 줄')]


def main(repo, out, tab):
    os.makedirs(out, exist_ok=True); fatal = []
    for f in glob.glob(os.path.join(out, 'cv*.png')) + glob.glob(os.path.join(out, '_marks_cover.json')): os.remove(f)   # 지난 결과가 섞이지 않게
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=repo)
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), h); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    meta, errs = {}, []
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--lang=ko-KR'])
        ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1.25, service_workers='block', locale='ko-KR')
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:120])); pg.add_init_script(FREEZE)
        pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(3500); pg.add_style_tag(content=HIDE)
        if tab:
            try: pg.evaluate(tab); pg.wait_for_timeout(1500)
            except Exception as e: errs.append('tab ' + str(e)[:80])
        FIND = "()=>{try{MMCover.ensure()}catch(e){};return !!document.querySelector('.mm-cover')}"
        if not pg.evaluate(FIND):   # 계산서가 아직 안 그려진 도구 — 글자로 A4 · 계산서 · 출력 탭을 찾아 누름(--tab 이 없을 때)
            pg.evaluate(TABJS)
            pg.wait_for_timeout(1800)
        disc = pg.evaluate("()=>{try{MMCover.ensure()}catch(e){};const c=document.querySelector('.mm-cover');if(!c)return null;"
                           "const h=document.createElement('div');h.id='mmcap';h.style.cssText='position:absolute;left:0;top:0;z-index:99999;background:#e9ecf1;padding:20px 20px 20px 46px;width:761px';"
                           "const k=c.cloneNode(true);k.style.boxShadow='0 2px 10px rgba(0,0,0,.18)';k.style.background='#fff';h.appendChild(k);document.body.appendChild(h);scrollTo(0,0);return c.getAttribute('data-disc');}")
        if not disc: errs.append('갑지 없음'); fatal.append('갑지 없음')
        else:
            def shot(sid, sel, marks):
                info = pg.evaluate("""([sel,marks])=>{const e=document.querySelector(sel);const r=e.getBoundingClientRect();const c={x:r.left+scrollX,y:r.top+scrollY,width:r.width,height:r.height};
                  const m=[];marks.forEach(([q,l])=>{const t=e.querySelector(q);if(!t||!t.getClientRects().length)return;const a=t.getBoundingClientRect();
                  m.push({n:m.length+1,label:l,x:+(sel==='#mmcap'?0.6:(a.left-r.left)/r.width*100).toFixed(2),   /* 갑지 그림은 번호를 왼쪽 여백에 — 글자를 가리지 않게 */
                  y:+((a.top-r.top)/r.height*100).toFixed(2),w:+(a.width/r.width*100).toFixed(2),h:+(a.height/r.height*100).toFixed(2)});});return {c,m};}""", [sel, marks])
                pg.screenshot(path=os.path.join(out, sid + '.png'), clip=info['c'], full_page=True)
                meta[sid] = {'w': round(info['c']['width']), 'h': round(info['c']['height']), 'marks': info['m']}
            shot('cv1_cover', '#mmcap', MARKS); meta['cv1_cover']['disc'] = disc
            pg.evaluate("document.documentElement.classList.add('mmcv-mono')"); pg.wait_for_timeout(200)
            shot('cv2_mono', '#mmcap', []); pg.evaluate("document.documentElement.classList.remove('mmcv-mono');document.getElementById('mmcap').remove()")
            TGQ = "()=>{const t=document.querySelector('.mm-cover-tg');if(!t)return 0;if(!t.getClientRects().length)return -1;t.scrollIntoView({block:'center'});return 1;}"
            tg = pg.evaluate(TGQ)
            if tg == -1 and not tab:   # 선택칸이 숨은 탭에 있음 — 글자로 A4 · 계산서 · 출력 탭을 찾아 누름
                pg.evaluate(TABJS); pg.wait_for_timeout(1500); tg = pg.evaluate(TGQ)
            if tg == -1: errs.append('선택칸이 숨은 탭에 있음 — --tab 로 그 탭을 열 것'); fatal.append('선택칸 못 찍음')
            if tg == 1:
                pg.wait_for_timeout(300)
                info = pg.evaluate("""()=>{const t=document.querySelector('.mm-cover-tg');let p=t.parentElement;while(p&&p.getBoundingClientRect().width<240)p=p.parentElement;
                  const r=p.getBoundingClientRect(),a=t.getBoundingClientRect(),pad=10;const c={x:Math.max(0,r.left-pad,a.left-520),   /* 선택칸 왼쪽 520px 까지만 */ y:Math.max(0,Math.min(r.top,a.top)-pad),width:0,height:0};
                  c.width=Math.min(innerWidth-c.x,Math.max(r.right,a.right)+pad-c.x,a.right+300-c.x);   /* 선택칸 오른쪽 300px 까지만 — 그림이 너무 넓으면 글자가 작아짐 */c.height=Math.min(innerHeight-c.y,Math.max(r.bottom,a.bottom)+pad-c.y);
                  return {c,m:[{n:1,label:'갑지 포함 — 끄면 본문만',x:+(((a.right+34>c.x+c.width?a.left-30:a.right+4)-c.x)/c.width*100).toFixed(2),   /* 번호는 선택칸 오른쪽에(글자를 가리지 않게) */
                    y:+((a.top-c.y)/c.height*100).toFixed(2),w:+(a.width/c.width*100).toFixed(2),h:+(a.height/c.height*100).toFixed(2)}]};}""")
                pg.screenshot(path=os.path.join(out, 'cv3_toggle.png'), clip=info['c'])
                meta['cv3_toggle'] = {'w': round(info['c']['width']), 'h': round(info['c']['height']), 'marks': info['m']}
        b.close()
    srv.shutdown()
    if fatal:   # v1.3 R1 — 실패면 _marks_cover.json 을 쓰지 않고 1로 끝냄(합치기가 기존 그림 항목을 지우지 않게)
        print(json.dumps({'disc': disc, 'errs': errs, 'fatal': fatal}, ensure_ascii=False)); sys.exit(1)
    json.dump(meta, open(os.path.join(out, '_marks_cover.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'disc': disc, 'sizes': {k: f"{v['w']}x{v['h']} 표시{len(v['marks'])}" for k, v in meta.items()}, 'errs': errs}, ensure_ascii=False))


if __name__ == '__main__':
    a = sys.argv[1:]; tab = ''
    if '--tab' in a: i = a.index('--tab'); tab = a[i + 1]; del a[i:i + 2]
    if len(a) != 2: print(__doc__); sys.exit(1)
    main(os.path.abspath(a[0]), os.path.abspath(a[1]), tab)

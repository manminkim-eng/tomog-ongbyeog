# -*- coding: utf-8 -*-
"""MM-MANUAL v1.1 공통 절 — 「💾 저장 · 불러오기 · 초기화 · 처음 값」 (2026-12-19, MIN 「계획 승인」 — 80.업무관리\\04.작업지시서\\전체웹_저장불러오기_02_확대·매뉴얼_검토_2026-12-19.md)
   정본: Z:\\MIN-A\\01.만민자료\\02.설계자료\\11.개발자료\\72.개발자료[매뉴공통]\\버전s-1.1\\manmin-manual-v1.1\\  — 각 매뉴얼 _tools 의 사본은 직접 고치지 말 것(inject.py --save 로 넣고 --check 로 점검).
   쓰는 법(각 도구 gen_manual_*.py):
       from mm_save_section import save_section, SAVE_TITLE
       TOC 의 3장 목록에 (hid, SAVE_TITLE) 한 줄, 본문 3장 끝에 save_section(hid, '3-N', tool='도구 이름', ...) 한 줄.
   그림마다 범례를 붙인다(번호 표시 수 = 범례 수 — 각 매뉴얼 검증 스크립트가 본다).
   그림: mm_save_capture.js 가 찍은 sv1_dialog · sv2_reset · sv3_out · sv4_bar · sv5_undo(webp) + images/_marks.json 항목 — 그림이 없으면 그 그림만 빼고 글로만 쓴다.
   글은 모든 도구가 같다(공통 원본 75 MM-SAVE 의 동작). 도구마다 다른 것은 인자로만: 초기화 단추 자리 · 공사명/작성자 칸 이름 · 공사명 처음 값 글자."""
import os

SAVE_TITLE = '저장 · 불러오기 · 초기화'
EXN = '만민 건축사 신사옥 신축공사'
EXA = '(주)대성건축사사무소 김만민'


def _f(sid, cap, legend=None, narrow=False):
    from manual_engine import fig, MARKS
    return fig(sid, cap, legend, narrow=narrow) if sid in MARKS else ''


def save_section(hid, num, *, tool, reset='오른쪽 아래 「🔄 초기화」 단추', name_label='공사명', author_label='작성자', name_text=None, has_ex=True):
    """hid = 절 id(예: 's3-15') · num = 절 번호 글자(예: '3-15') · tool = 도구 이름 · reset = 이 도구의 초기화 단추 자리 설명
       name_label · author_label = 이 도구의 칸 이름(설계자 · 사업명 · 용역명 등) · name_text = 공사명 처음 값(도구별 글자, 없으면 EXN)
       has_ex = 공사명 · 작성자 칸이 있는 도구인지(없으면 처음 값 문단을 뺌)"""
    from manual_engine import T, MARKS   # 엔진은 매뉴얼마다 _tools 에 있음(소방 · 기계 · 건축 갈래 모두 fig · T · MARKS 같은 이름)
    if has_ex != ('sv3_out' in MARKS):   # 회귀 5차 — 처음 값 칸 유무와 sv3(출력 전 확인) 그림이 어긋나면 알림
        import sys as _s; print(f'[mm_save_section] 경고: has_ex={has_ex} 인데 sv3_out 그림 ' + ('없음 — 출력 단추 · data-ex 확인' if has_ex else '있음 — has_ex=True 로'), file=_s.stderr)
    nt = name_text or EXN
    rows = [
        ['💾 파일로 저장', '입력한 값 전체를 <b>.json 파일 하나</b>로 내려받습니다. 파일 이름은 「MANMIN_도구_사업명_날짜.json」. 휴대폰은 다운로드 폴더(아이폰은 「파일」 앱)에 저장됩니다.'],
        ['📤 공유', '휴대폰 · 태블릿에서만 보입니다 — 저장 파일을 카카오톡 · 메일 · 「파일에 저장」으로 바로 보냅니다.'],
        ['📂 파일 불러오기', '저장한 파일을 고르면 입력값을 되살리고 결과 · A4 를 다시 계산합니다. 다른 도구의 파일 · 「현장 파일」 · 부하계산(.rts)은 열지 않고 어디서 여는지 알려 줍니다. 판이 다른 파일은 아는 칸만 채우고 모르는 칸 수를 알려 줍니다.'],
        ['🗂 이 브라우저 저장 목록', '이름을 붙여 이 브라우저에 최근 10건까지 보관합니다(넘치면 가장 오래된 것부터 지움). 목록에서 「열기」 · 「지우기」.'],
        ['자동 임시 저장', '입력이 바뀌면 2초 뒤 저절로 임시 저장합니다. 저장하지 않고 창을 닫았다가 다시 열면 화면 위에 「저장 안 된 작업이 있습니다 — 되살리기 / 버리기」 띠가 뜹니다. 「🧹 자동 임시 저장 지우기」로 지웁니다.'],
        ['건물개요도 바꾸기', '파일을 불러올 때 이 칸을 켜야만 모든 도구가 함께 쓰는 건물개요(「🏢 건물개요」)도 파일 값으로 바뀝니다(기본 꺼짐).'],
    ]
    if has_ex:
        rows.insert(4, ['👤 내 정보', f'작성자를 한 번 등록하면 이 브라우저의 모든 MANMIN 도구가 처음 {author_label}를 그 이름으로 채웁니다. 「지우기」로 처음 값({EXA})으로 돌아갑니다.'])
    out = [f'<h3 id="{hid}">{num}. {SAVE_TITLE}</h3>',
           f'<p>오른쪽 아래 「💾 저장」 단추를 누르면 저장 창이 열립니다. 저장 · 자동 임시 저장 · 저장 목록 · 내 정보는 <b>모두 이 기기(브라우저 · 설치 앱) 안에만</b> 남고 서버 · GitHub 로는 보내지 않습니다 — 다른 사람의 저장값과 섞이지 않고, 다른 기기 · 브라우저로 옮길 때는 파일로 저장해 그쪽에서 불러옵니다. 파일에는 사업명 · 주소가 들어갈 수 있으니 보낼 곳을 확인하세요. 비밀번호 · 인증키 칸은 저장하지 않습니다.</p>',
           _f('sv1_dialog', f'「💾 저장」 창 — {tool}', ['💾 파일로 저장', '📂 파일 불러오기', '이 브라우저 저장 목록 — 이름 붙여 저장'] + (['👤 내 정보'] if has_ex else []) + ['🔄 입력 전체 초기화', '🧹 자동 임시 저장 지우기']),
           '<div class="k1">' + T(rows, ['기능', '설명']) + '</div>',   # k1 = 좁은 화면 카드형 표(46종 엔진 공통)
           _f('sv4_bar', '다시 열었을 때 — 「되살리기 / 버리기」 띠', ['되살리기 — 임시 저장 값으로 채움', '버리기 — 임시 저장을 지움']),
           f'<p><b>🔄 입력 전체 초기화</b> — {reset} 또는 저장 창의 「🔄 입력 전체 초기화」를 누르면 확인 창이 먼저 뜹니다. 「초기화」를 누르면 입력 · 결과 · A4 가 화면을 처음 연 상태로 돌아가고, 화면 아래 「↩ 되돌리기」로 <b>초기화 직전 값을 한 번</b> 되살릴 수 있습니다(저장 창에도 「↩ 초기화 되돌리기」가 남습니다).</p>',
           '<div class="pair"><div>' + _f('sv2_reset', '초기화 확인 창', ['🔄 초기화', '취소']) + '</div><div>' + _f('sv5_undo', '초기화 뒤 — 「↩ 되돌리기」 띠', ['↩ 되돌리기 — 초기화 직전 값']) + '</div></div>' if ('sv2_reset' in MARKS or 'sv5_undo' in MARKS) else '']
    if has_ex:
        out += [f'<p><b>{name_label} · {author_label} 처음 값</b> — 새로 열면 {name_label} 「{nt}」, {author_label} 「{EXA}」로 시작합니다(MANMIN 도구 개발자 소개를 겸한 처음 값). 칸을 처음 누르면 글자 전체가 선택되어 바로 고쳐 쓸 수 있고, 초기화 뒤에도 이 값으로 돌아갑니다. 처음 값 그대로 인쇄 · PDF · JPG 를 누르면 「✏️ 고치기 / 그대로 출력」을 한 번 묻습니다. 「👤 내 정보」를 등록했다면 {author_label}는 그 이름으로 시작하므로 {author_label} 때문에는 묻지 않습니다.</p>',
                _f('sv3_out', '처음 값 그대로 출력할 때 — 확인 창', ['✏️ 고치기 — 그 칸으로 이동', '그대로 출력'], narrow=True)]
    out.append(f'<div class="tip">저장 파일은 이 도구({tool})에서만 열립니다. 저장 · 불러오기는 입력값만 다루며 계산식 · 판정은 그때 판의 도구로 다시 계산합니다(공통 원본 MM-SAVE).</div>')
    return '\n'.join(x for x in out if x)


def merge(raw, manual):
    """python mm_save_section.py merge <raw> <manual> — mm_save_capture.js 결과(sv*.png · _marks_save.json)를 webp 로 바꿔 images/ 에 넣고 _marks.json 에 합친다"""
    import json, glob
    from PIL import Image
    mk = json.load(open(os.path.join(raw, '_marks_save.json'), encoding='utf-8'))
    for f in sorted(glob.glob(os.path.join(raw, 'sv*.png'))):
        Image.open(f).convert('RGB').save(os.path.join(manual, 'images', os.path.basename(f)[:-4] + '.webp'), quality=82, method=6)
    p = os.path.join(manual, 'images', '_marks.json'); b = open(p, 'rb').read(); crlf = b'\r\n' in b
    if crlf and b.count(b'\r\n') != b.count(b'\n'): raise SystemExit('줄바꿈 섞임 — 중단 ' + p)   # inject.py 와 같은 기준
    d = json.loads(b.decode('utf-8')); d.update(mk)
    t = json.dumps(d, ensure_ascii=False, indent=1)
    open(p, 'wb').write((t.replace('\n', '\r\n') if crlf else t).encode('utf-8'))
    print('합침', sorted(mk))


if __name__ == '__main__':
    import sys
    if len(sys.argv) == 4 and sys.argv[1] == 'merge': merge(sys.argv[2], sys.argv[3])
    else: print(__doc__)

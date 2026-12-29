# -*- coding: utf-8 -*-
"""MM-MANUAL v1.4 공통 절 — 「갑지(표지)」 (v1.4 2026-12-29 §25-6-267 매뉴얼 회차 MIN 「안 1 승인」 — JPG 갑지 공종색 반영 · v1.3 2026-12-28, 갑지 매뉴얼 회차 MIN 「계획 승인」 — 80.업무관리\\04.작업지시서\\전체웹_갑지_공종별테마_검토_2026-12-28.md)
   정본: Z:\\MIN-A\\01.만민자료\\02.설계자료\\11.개발자료\\72.개발자료[매뉴공통]\\버전s-1.4\\manmin-manual-v1.4\\  — 각 매뉴얼 _tools 의 사본은 직접 고치지 말 것(inject.py --cover 로 넣고 --check 로 점검).
   쓰는 법(각 도구 gen_manual_*.py):
       from mm_cover_section import cover_section, COVER_TITLE
       TOC 의 3장 목록 끝에 (hid, COVER_TITLE) 한 줄, 본문 3장 끝에 cover_section(hid, '3-N', tool='도구 이름') 한 줄.
   그림: mm_cover_capture.py 가 찍은 cv1_cover(화면 · JPG — 공종색) · cv2_mono(인쇄 · PDF — 흑백) · cv3_toggle(「갑지 포함」 선택칸 — 있는 도구만) + images/_marks.json 항목.
   범례는 그림의 번호 표시 이름을 그대로 쓴다(번호 수 = 범례 수). 그림이 없으면 그 그림만 빼고 글로만 쓴다.
   글은 모든 도구가 같다(공통 원본 79 MM-COVER 의 동작). 도구마다 다른 것은 도구 이름 · 선택칸 유무(그림 cv3 유무로 판단)뿐."""

COVER_TITLE = '갑지(표지)'
KO = {'F': '소방', 'M': '기계설비', 'A': '건축', 'S': '구조', 'C': '토목'}


def _f(sid, cap, narrow=False):
    from manual_engine import fig, MARKS
    if sid not in MARKS: return ''
    leg = [k['label'] for k in MARKS[sid].get('marks', []) if 'label' in k] or None
    return fig(sid, cap, leg, narrow=narrow)


def cover_section(hid, num, *, tool):
    """hid = 절 id(예: 's3-14') · num = 절 번호 글자(예: '3-14') · tool = 도구 이름"""
    from manual_engine import T, MARKS
    disc = (MARKS.get('cv1_cover', {}).get('disc') or '')
    dk = f'「{disc} {KO[disc]}」' if disc in KO else '공종 글자'
    tg = 'cv3_toggle' in MARKS
    rows = [
        ['공종 표시', f'왼쪽 위 {dk} 글자와 오른쪽 가장자리 탭 자리로 공종을 구별합니다 — 흑백 인쇄에서도 탭 자리로 구별됩니다.'],
        ['제목 · 영문 · 기준', '이 도구가 정한 계산서 이름 · 영문 이름 · 근거 기준 글입니다(입력으로 바뀌지 않음).'],
        ['공사명 · 작성자', '「🏢 건물개요」(공통 원본 MM-PROJECT) 또는 이 도구의 프로젝트 정보 칸에 적은 값을 씁니다. 비어 있으면 「—」로 찍힙니다. 작성자는 「👤 내 정보」를 등록했으면 그 이름입니다.'],
        ['작성일 · 연도', '출력한 날(기기 날짜)이 저절로 들어갑니다.'],
        ['근거 줄', '계산서 바닥글의 근거 기준과 같은 글입니다.'],
    ]
    out = [f'<h3 id="{hid}">{num}. {COVER_TITLE}</h3>',
           '<p>인쇄 · PDF · JPG 로 내보내는 계산서 맨 앞에 <b>갑지(표지) 한 장</b>이 붙습니다. 갑지가 1쪽이고 계산서 본문은 2쪽부터이며, 쪽 번호도 갑지를 1쪽으로 셉니다. 갑지 쪽에는 바닥글을 찍지 않습니다. JPG 는 갑지가 첫 장으로 따로 저장됩니다.</p>',
           '<p><b>색</b> — 화면과 <b>JPG 저장</b>은 공종색 그대로이고, <b>인쇄 · PDF</b> 로 나가는 갑지는 <b>흑백</b>입니다(컬러 프린터에서도 같음).</p>',
           ('<div class="pair"><div>' + _f('cv1_cover', f'화면 · JPG 저장 갑지 — 공종색 · {tool}') + '</div><div>' + _f('cv2_mono', '인쇄 · PDF 갑지 — 흑백') + '</div></div>') if ('cv1_cover' in MARKS and 'cv2_mono' in MARKS) else _f('cv1_cover', f'화면 · JPG 저장 갑지 — 공종색 · {tool}', narrow=True),
           '<div class="k1">' + T(rows, ['항목', '설명']) + '</div>']
    if tg:
        out += ['<p><b>「갑지 포함」 선택칸</b> — 계산서 본문이 1쪽인 도구라 출력 단추 옆에 선택칸이 있습니다. 끄면 갑지 없이 예전처럼 본문만 출력되고, 이 브라우저가 그 선택을 기억합니다(처음은 켜짐).</p>',
                _f('cv3_toggle', '「갑지 포함」 선택칸')]
    out.append('<div class="tip">갑지 값은 출력할 때마다 새로 채웁니다. 공사명을 바꾸려면 「🏢 건물개요」나 프로젝트 정보 칸을 고치세요. 갑지는 계산 내용 · 판정과 상관없습니다(공통 원본 MM-COVER).</div>')
    return '\n'.join(x for x in out if x)


def merge(raw, manual):
    """python mm_cover_section.py merge <raw> <manual> — mm_cover_capture.py 결과(cv*.png · _marks_cover.json)를 webp 로 바꿔 images/ 에 넣고 _marks.json 에 합친다"""
    import json, glob, os
    from PIL import Image
    q = os.path.join(raw, '_marks_cover.json')
    if not os.path.exists(q): raise SystemExit('캡처 결과 없음 — 합치지 않음(기존 그림 · 항목 그대로) ' + raw)   # v1.3 R1
    mk = json.load(open(q, encoding='utf-8'))
    if 'cv1_cover' not in mk or 'cv2_mono' not in mk: raise SystemExit('갑지 그림 빠짐 — 합치지 않음 ' + raw)
    miss = [k for k in mk if not os.path.exists(os.path.join(raw, k + '.png'))]
    if miss: raise SystemExit('그림 파일 없음 ' + ','.join(miss) + ' — 합치지 않음 ' + raw)
    for f in sorted(glob.glob(os.path.join(raw, 'cv*.png'))):
        Image.open(f).convert('RGB').save(os.path.join(manual, 'images', os.path.basename(f)[:-4] + '.webp'), quality=82, method=6)
    p = os.path.join(manual, 'images', '_marks.json'); b = open(p, 'rb').read(); crlf = b'\r\n' in b
    if crlf and b.count(b'\r\n') != b.count(b'\n'): raise SystemExit('줄바꿈 섞임 — 중단 ' + p)
    d = json.loads(b.decode('utf-8'))
    for k in [k for k in d if k.startswith('cv') and k not in mk]: del d[k]   # 선택칸을 뺀 도구 등 — 옛 cv 항목 정리
    d.update(mk)
    t = json.dumps(d, ensure_ascii=False, indent=1)
    open(p, 'wb').write((t.replace('\n', '\r\n') if crlf else t).encode('utf-8'))
    print('합침', sorted(mk))


if __name__ == '__main__':
    import sys
    if len(sys.argv) == 4 and sys.argv[1] == 'merge': merge(sys.argv[2], sys.argv[3])
    else: print(__doc__)

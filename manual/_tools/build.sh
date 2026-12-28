#!/bin/bash
# 토목옹벽 매뉴얼 전체 재생성: 캡처 → WebP → HTML → PDF → 좁은 화면 점검   usage: LANG=ko_KR.UTF-8 bash build.sh <repoDir> <rawDir>
set -e; REPO="$(cd "$1" && pwd)"; RAW="$2"; mkdir -p "$RAW"; RAW="$(cd "$RAW" && pwd)"; cd "$(dirname "$0")"; M="$REPO/manual"; mkdir -p "$M/images"
node capture_rw.js "$REPO" "$RAW" > "$RAW/_log.json"
if [ "$3" != "--nocap" ]; then node mm_save_capture.js "$REPO" "$RAW/sv" > "$RAW/_log_sv.json"; fi   # MM-MANUAL v1.1 공통 절 그림(72 원본)
if [ "$3" != "--nocap" ]; then python3 mm_cover_capture.py "$REPO" "$RAW/cv" > "$RAW/_log_cv.json"   # MM-MANUAL v1.3 갑지 절 그림(72 원본) — 선택칸이 숨은 탭이면 --tab "<JS>"
cp "$RAW/_example.json" ./_example.json
python3 - "$RAW" "$M" <<'PY'
import sys,glob,os,shutil
from PIL import Image
raw,M=sys.argv[1],sys.argv[2]
for f in sorted(glob.glob(raw+'/s*.png')):
    Image.open(f).convert('RGB').save(M+'/images/'+os.path.basename(f)[:-4]+'.webp',quality=82,method=6)
shutil.copy(raw+'/_marks.json',M+'/images/_marks.json')
PY
python3 mm_save_section.py merge "$RAW/sv" "$M"   # 공통 절 그림 webp · _marks.json 합치기(위에서 _marks.json 을 통째로 덮으므로 그 뒤에)
python3 mm_cover_section.py merge "$RAW/cv" "$M"   # 갑지 절 그림 합치기
MANUAL_DIR="$M" python3 gen_manual_rw.py
node pdf_rw.js "$M" 옹벽구조물안전성검토시스템_사용자매뉴얼_Ver-6.1.pdf "옹벽 구조물 안전성 검토 시스템 사용자 매뉴얼 Ver-6.1"
node audit_responsive.js "$M/index.html" > "$RAW/_audit.json"

#!/bin/bash
# Dựng lại toàn bộ từ số không: kiểm phim -> 3 ảnh -> chuyen-canh.mp4 -> canh.blend -> glb/ -> kiểm glb.
#   bash art/blender/lam.sh              làm hết
#   bash art/blender/lam.sh kiem|anh|phim|blend|glb     chỉ một chặng
#   bash art/blender/lam.sh ne nu        giải lại đường tay né người (ne_do.json), rồi xuất và kiểm năm glb nữ; hai chặng này chỉ chạy khi gọi tên
# BLENDER=/đường/dẫn/Blender nếu không cài ở chỗ mặc định. MAY=số tiến trình song song (mặc định 3).
set -euo pipefail
cd "$(dirname "$0")"
B="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"; MAY="${MAY:-3}"
export PYTHONDONTWRITEBYTECODE=1
if [ -z "${PY:-}" ]; then for PY in "$(dirname "$B")"/../Resources/*/python/bin/python3.* "$(dirname "$B")"/*/python/bin/python3.*; do [ -x "$PY" ] && break; done; fi  # python có numpy đi kèm Blender
T="$(mktemp -d "${TMPDIR:-/tmp}/ghcg.XXXXXX")"; echo "nhật ký: $T"
bl() { local ten="$1"; shift  # chạy một script Blender, hỏng thì in lỗi và dừng
  "$B" -b --python-exit-code 1 -P "$@" > "$T/$ten.log" 2>&1 || { echo "STAGE_FAILED $ten  ($T/$ten.log)"; grep -E "STAGE_FAILED|rror|line [0-9]" "$T/$ten.log" | tail -8; return 1; }; }
cho() { local p loi=0; for p in "$@"; do wait "$p" || loi=1; done; return $loi; }

kiem() { local p=(); for d in "0 144" "144 176" "176 288"; do bl "kiem_${d%% *}" kiem_phim.py -- 2 $d & p+=($!); done; cho "${p[@]}"
  p=(); for d in "rua dong_nat" "lang tra_da" tieu_cuc; do bl "clip_${d%% *}" kiem_clip.py -- $d & p+=($!); done; cho "${p[@]}"
  p=(); for d in "rua" "dong_nat" "lang tra_da" tieu_cuc; do bl "do_${d%% *}" kiem_do.py -- $d & p+=($!); done; cho "${p[@]}"; grep -h "TRUOT\|XOAY" "$T/kiem_0.log"
  "$PY" kiem_xo_xat.py > "$T/xo_xat.log" 2>&1 || { echo "STAGE_FAILED kiem_xo_xat  ($T/xo_xat.log)"; grep -E "không đạt|STAGE_FAILED|Error" "$T/xo_xat.log" | tail -8; return 1; }; }
anh() { local p=(); for a in ra-mat ban-choi tau-hoa; do bl "anh_$a" hinh.py -- $a "$PWD/$a.png" 1920 1080 48 & p+=($!); done; cho "${p[@]}"; }
phim() { local p=() i; for ((i = 0; i < MAY; i++)); do bl "phim_$i" lam_phim.py -- "$T/khung" 1920 1080 $i 288 $MAY 24 & p+=($!); done; cho "${p[@]}"
  [ "$(ls "$T/khung" | wc -l)" -eq 288 ] || { echo "STAGE_FAILED phim: thiếu khung"; return 1; }
  ffmpeg -v error -y -framerate 24 -i "$T/khung/%04d.png" -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart chuyen-canh.mp4
  ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,pix_fmt -of csv=p=0 chuyen-canh.mp4; }
blend() { bl blend lam_phim.py -- luu "$PWD/canh.blend"
  if [ "$(stat -f %z canh.blend 2>/dev/null || stat -c %s canh.blend)" -gt 20000000 ]; then echo "canh.blend quá 20 MB, không giữ"; rm canh.blend; fi; }
glb() { local p=(); bl glb_1 xuat_glb.py -- rua-nui dong-tac dao-cu & p+=($!); bl glb_2 xuat_glb.py -- dong-nat lang-vuon & p+=($!); bl glb_3 xuat_glb.py -- tra-da giao-nham san-khau & p+=($!); cho "${p[@]}"
  p=(); for g in rua-nui dong-nat lang-vuon tra-da giao-nham; do bl "kglb_$g" kiem_glb.py -- "$T/clip" $g ra_mat & p+=($!); done; cho "${p[@]}"; grep -h "TAM_GIAC\|TRUC" "$T"/kglb_*.log | cut -c1-90; }
ne() { local g; for g in nam nu; do MAY="$MAY" "$PY" ne_do.py $g > "$T/ne_$g.log" 2>&1 || { echo "STAGE_FAILED ne $g  ($T/ne_$g.log)"; grep -E "CÒN|GIẬT|Error" "$T/ne_$g.log" | tail -8; return 1; }; done; }
nu() { local p=(); bl nu_1 xuat_nu.py -- rua dong_nat & p+=($!); bl nu_2 xuat_nu.py -- lang tra_da & p+=($!); bl nu_3 xuat_nu.py -- tieu_cuc & p+=($!); cho "${p[@]}"
  local c; for c in glb dang; do p=(); for d in rua dong_nat lang; do bl "knu_${c}_$d" kiem_nu.py -- $d $c & p+=($!); done; cho "${p[@]}"; p=(); for d in tra_da tieu_cuc; do bl "knu_${c}_$d" kiem_nu.py -- $d $c & p+=($!); done; cho "${p[@]}"; done; }

for c in ${@:-kiem anh phim blend glb}; do case $c in kiem|anh|phim|blend|glb|ne|nu) t=$SECONDS; $c; echo "STAGE_DONE $c ($((SECONDS - t)) giây)";; *) echo "không có chặng $c"; exit 2;; esac; done

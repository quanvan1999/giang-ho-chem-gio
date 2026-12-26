#!/bin/sh
# Đưa mẫu 3D từ Blender sang web. Nhân vật và động tác được nén, còn khoảng một phần ba dung lượng tải.
# san-khau và dao-cu giữ nguyên: nén sẽ dời gốc toạ độ từng món, mà web đặt ghế, chén theo gốc đó.
#   pnpm mau [thư mục nguồn] [thư mục đích]
set -eu
NGUON="${1:-art/blender/glb}"; DICH="${2:-public/mau}"; G=./node_modules/.bin/gltf-transform
TAM="$(mktemp -d)"; trap 'rm -rf "$TAM"' EXIT; mkdir "$TAM/ra"
pids=""
for f in "$NGUON"/*.glb; do
  t="$(basename "$f")"
  case "$t" in san-khau.glb|dao-cu.glb) cp "$f" "$TAM/ra/$t"; continue;; esac
  ( $G resample "$f" "$TAM/$t" && $G meshopt "$TAM/$t" "$TAM/ra/$t" --level high ) > "$TAM/$t.log" 2>&1 & pids="$pids $!:$t"
done
for p in $pids; do wait "${p%%:*}" || { echo "Nén hỏng: ${p#*:}"; cat "$TAM/${p#*:}.log"; exit 1; }; done
# Đủ và lành hết rồi mới chép, để không bao giờ có bộ mẫu nửa cũ nửa mới.
cp "$TAM"/ra/*.glb "$DICH"/
du -ch "$DICH"/*.glb | tail -1

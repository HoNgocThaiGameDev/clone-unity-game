#!/usr/bin/env bash
# Thu bằng chứng từ thiết bị Android qua ADB, luôn dùng đúng serial.
#
#   adb_capture.sh info       <serial>
#   adb_capture.sh screencap  <serial> <out.png>
#   adb_capture.sh record     <serial> <out.mp4> [giây, mặc định 15, tối đa 180]
#   adb_capture.sh logcat     <serial> <package> <out.txt> [giây, mặc định 20]
#   adb_capture.sh pull-apk   <serial> <package> <out-dir>
#
# Mỗi lệnh in SHA-256 và timestamp của file kết quả để ghi vào manifest.
# Không cài, gỡ hay xóa dữ liệu app trên thiết bị.

set -euo pipefail

die() { echo "lỗi: $*" >&2; exit 1; }
need() { [ "$#" -ge "$1" ] || die "thiếu tham số; xem đầu file để biết cú pháp"; }
sha() { if command -v shasum >/dev/null; then shasum -a 256 "$1" | cut -d' ' -f1; else sha256sum "$1" | cut -d' ' -f1; fi; }
stamp() { date -u +%Y-%m-%dT%H:%M:%SZ; }
report() { echo "file=$1 sha256=$(sha "$1") captured_at=$(stamp)"; }

command -v adb >/dev/null || die "không có adb"
cmd="${1:-}"; shift || true

case "$cmd" in
  info)
    need 1 "$@"; s="$1"
    echo "serial=$s"
    echo "model=$(adb -s "$s" shell getprop ro.product.model | tr -d '\r')"
    echo "android=$(adb -s "$s" shell getprop ro.build.version.release | tr -d '\r')"
    echo "abi=$(adb -s "$s" shell getprop ro.product.cpu.abi | tr -d '\r')"
    echo "size=$(adb -s "$s" shell wm size | tr -d '\r' | sed 's/.*: //' | tail -1)"
    echo "density=$(adb -s "$s" shell wm density | tr -d '\r' | sed 's/.*: //' | tail -1)"
    ;;
  screencap)
    need 2 "$@"; s="$1"; out="$2"
    mkdir -p "$(dirname "$out")"
    # exec-out giữ nguyên bytes PNG (shell sẽ đổi \n thành \r\n trên một số máy).
    adb -s "$s" exec-out screencap -p > "$out"
    [ -s "$out" ] || die "ảnh rỗng"
    report "$out"
    ;;
  record)
    need 2 "$@"; s="$1"; out="$2"; secs="${3:-15}"
    [ "$secs" -le 180 ] || die "screenrecord tối đa 180 giây"
    remote="/sdcard/clone_capture_$$.mp4"
    mkdir -p "$(dirname "$out")"
    echo "đang quay $secs giây..."
    adb -s "$s" shell screenrecord --time-limit "$secs" "$remote"
    adb -s "$s" pull "$remote" "$out" >/dev/null
    adb -s "$s" shell rm -f "$remote"
    report "$out"
    if command -v ffprobe >/dev/null; then
      ffprobe -v error -select_streams v:0 -show_entries stream=width,height,avg_frame_rate,nb_frames \
        -of default=nw=1 "$out" | sed 's/^/  /'
    fi
    ;;
  logcat)
    need 3 "$@"; s="$1"; pkg="$2"; out="$3"; secs="${4:-20}"
    mkdir -p "$(dirname "$out")"
    pid=$(adb -s "$s" shell pidof "$pkg" | tr -d '\r' || true)
    [ -n "$pid" ] || die "app $pkg chưa chạy"
    echo "ghi logcat pid=$pid trong $secs giây..."
    adb -s "$s" logcat -c
    # macOS không có `timeout` mặc định: chạy nền rồi dừng sau $secs giây.
    adb -s "$s" logcat --pid="$pid" -v threadtime > "$out" &
    lp=$!
    sleep "$secs"
    kill "$lp" 2>/dev/null || true
    wait "$lp" 2>/dev/null || true
    report "$out"
    ;;
  pull-apk)
    need 3 "$@"; s="$1"; pkg="$2"; dir="$3"
    mkdir -p "$dir"
    paths=$(adb -s "$s" shell pm path "$pkg" | tr -d '\r' | sed 's/^package://')
    [ -n "$paths" ] || die "không tìm thấy package $pkg"
    dump=$(adb -s "$s" shell dumpsys package "$pkg" | tr -d '\r')
    vname=$(echo "$dump" | sed -n 's/.*versionName=//p' | head -1)
    vcode=$(echo "$dump" | sed -n 's/.*versionCode=\([0-9]*\).*/\1/p' | head -1)
    echo "package=$pkg versionName=$vname versionCode=$vcode serial=$s"
    for p in $paths; do
      local_file="$dir/$(basename "$p")"
      adb -s "$s" pull "$p" "$local_file" >/dev/null
      report "$local_file"
    done
    ;;
  *)
    sed -n '2,12p' "$0"; exit 1 ;;
esac

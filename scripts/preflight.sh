#!/usr/bin/env bash
# Preflight cho skill clone-unity-game.
# Báo công cụ có sẵn, thiết bị ADB, phiên bản Unity và framework của dự án.
# Dùng: scripts/preflight.sh [đường-dẫn-dự-án-unity]   (mặc định: thư mục hiện tại)
# Chỉ đọc, không cài đặt hay sửa gì.

set -u
PROJECT="${1:-.}"

have() { command -v "$1" >/dev/null 2>&1; }
row() { printf '%-22s %s\n' "$1" "$2"; }

echo "== Công cụ =="
for tool in git python3 adb ffmpeg ffprobe ghidra analyzeHeadless jadx Cpp2IL; do
  if have "$tool"; then row "$tool" "có ($(command -v "$tool"))"; else row "$tool" "KHÔNG"; fi
done

if have python3; then
  for mod in UnityPy PIL; do
    if python3 -c "import $mod" >/dev/null 2>&1; then
      ver=$(python3 -c "import $mod; print(getattr($mod, '__version__', '?'))" 2>/dev/null)
      row "python:$mod" "có ($ver)"
    else
      row "python:$mod" "KHÔNG (pip install $( [ "$mod" = PIL ] && echo Pillow || echo "$mod"))"
    fi
  done
fi

echo
echo "== Thiết bị ADB =="
if have adb; then
  adb devices -l 2>/dev/null | sed '1d;/^$/d' || true
  [ -z "$(adb devices 2>/dev/null | sed '1d;/^$/d')" ] && echo "(không có thiết bị)"
else
  echo "(không có adb: dùng ảnh/video người dùng cung cấp, ghi ca runtime là chưa xác minh)"
fi

echo
echo "== Dự án Unity: $PROJECT =="
PV="$PROJECT/ProjectSettings/ProjectVersion.txt"
if [ -f "$PV" ]; then
  row "Unity editor" "$(sed -n 's/^m_EditorVersion: //p' "$PV")"
else
  row "Unity editor" "không tìm thấy ProjectSettings/ProjectVersion.txt"
fi

if [ -d "$PROJECT/Assets/NebulaSoft Core" ]; then
  row "NebulaSoft Core" "có"
else
  row "NebulaSoft Core" "KHÔNG (dự án có thể chưa dùng GameFrameWorkPackage)"
fi
[ -d "$PROJECT/Assets/Project Files" ] && row "Project Files" "có" || row "Project Files" "KHÔNG"

if git -C "$PROJECT" rev-parse --git-dir >/dev/null 2>&1; then
  row "git tag" "$(git -C "$PROJECT" describe --tags --always 2>/dev/null)"
  row "git commit" "$(git -C "$PROJECT" rev-parse HEAD 2>/dev/null)"
  dirty=$(git -C "$PROJECT" status --porcelain 2>/dev/null | wc -l | tr -d ' ')
  row "thay đổi chưa commit" "$dirty file"
  if git -C "$PROJECT" check-ignore -q "Evidence/Storage/x" 2>/dev/null; then
    row "Evidence/Storage" "đã ignore"
  else
    row "Evidence/Storage" "CHƯA ignore: thêm templates/gitignore-evidence.txt vào .gitignore"
  fi
else
  row "git" "dự án không phải repo git"
fi

for scene in Init Menu Game; do
  f=$(find "$PROJECT/Assets" -name "$scene.unity" -not -path '*/NebulaSoft Core/*' 2>/dev/null | head -1)
  row "scene $scene" "${f:-KHÔNG tìm thấy}"
done

echo
echo "MCP (Unity MCP, REA, angr) không kiểm tra được từ shell: xem danh sách tool của phiên hiện tại."

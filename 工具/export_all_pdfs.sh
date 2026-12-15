#!/usr/bin/env bash
# 一键同步 06 课程 17 份 Microsoft YaHei + >=14pt PPTX 至跨设备阅读版 PDF（需本机安装 LibreOffice）
set -euo pipefail

COURSE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SOFFICE="${SOFFICE:-/Applications/LibreOffice.app/Contents/MacOS/soffice}"

if [ ! -x "$SOFFICE" ]; then
  SOFFICE="/opt/homebrew/bin/soffice"
fi

if [ ! -x "$SOFFICE" ]; then
  echo "未找到 LibreOffice ($SOFFICE)，请先安装或设置 SOFFICE 环境变量。" >&2
  exit 1
fi

cd "$COURSE_DIR"
"$SOFFICE" --headless --invisible --nocrashreport --nodefault --nofirststartwizard --nologo --norestore \
  -env:UserInstallation=file:///tmp/lo_profile_06 \
  --convert-to pdf --outdir "10-跨设备阅读版" \
  "02-授课PPT"/*.pptx \
  "09-整体说课PPT/工业互联网平台应用-整体说课.pptx"

cp "10-跨设备阅读版/工业互联网平台应用-整体说课.pdf" "09-整体说课PPT/工业互联网平台应用-整体说课.pdf"
echo "全部 17 份 PPTX 已同步导出为跨设备全嵌入 PDF。"

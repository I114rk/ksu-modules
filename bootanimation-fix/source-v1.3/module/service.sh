#!/system/bin/sh
MODDIR=${0%/*}
LOG=/data/adb/bootanim_fix.log
exec >>"$LOG" 2>&1
echo "[$(date)] bootanim-fix service start"

archive="$MODDIR/product/media/bootanimation-back.zip"
theme_archive="$MODDIR/data/system/theme/boots/bootanimation.zip"
fail=0
if [ ! -s "$archive" ]; then
  echo "ERROR module overlay missing: $archive"
  fail=1
else
  echo "OK module overlay: $(wc -c < "$archive") bytes"
  if command -v unzip >/dev/null 2>&1; then
    unzip -t "$archive" >/dev/null 2>&1 || { echo "ERROR bootanimation ZIP validation failed"; fail=1; }
  fi
fi

for p in /system/media/bootanimation.zip /product/media/bootanimation.zip /system/product/media/bootanimation.zip; do
  if [ -f "$p" ]; then
    echo "OK visible: $p ($(wc -c < "$p") bytes)"
  else
    echo "WARN absent: $p"
  fi
done

if [ "$fail" -eq 0 ]; then
  msg="Bootanimation Fix: overlay loaded. Log: /data/adb/bootanim_fix.log"
else
  msg="Bootanimation Fix: ERROR. Log: /data/adb/bootanim_fix.log"
fi
log -t BootAnimFix "$msg"
cmd notification post -S bigtext -t "Bootanimation Fix" bootanim_fix "$msg" 2>&1 || true
echo "[$(date)] result=$msg"

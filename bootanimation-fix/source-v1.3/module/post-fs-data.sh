#!/system/bin/sh
# KernelSU mounts the module's system/ tree as an overlay before boot animation starts.
MODDIR=${0%/*}
LOG=/data/adb/bootanim_fix.log
exec >>"$LOG" 2>&1
echo "[$(date)] bootanim-fix post-fs-data start"

archive="$MODDIR/product/media/bootanimation-back.zip"
theme_archive="$MODDIR/data/system/theme/boots/bootanimation.zip"
if [ -s "$archive" ]; then
  echo "OK module overlay present: $archive ($(wc -c < "$archive") bytes)"
else
  echo "ERROR module overlay missing: $archive"
fi

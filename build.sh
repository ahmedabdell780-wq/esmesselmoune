#!/usr/bin/env bash
# Render / CI build script — exit on first error
set -o errexit

pip install --no-cache-dir -r requirements.txt

# Optional bundles (kept for backward compatibility; ignored when absent)
if [ -f apps.zip ]; then
    echo "Extracting apps.zip..."
    unzip -o apps.zip -d apps/
fi
if [ -f media.zip ]; then
    echo "Extracting media.zip..."
    unzip -o media.zip -d media/
fi

python manage.py collectstatic --no-input
python manage.py migrate --no-input

# Create / repair the admin account if helper scripts are present
[ -f create_admin.py ] && python create_admin.py
[ -f fix_admin.py ] && python fix_admin.py
exit 0

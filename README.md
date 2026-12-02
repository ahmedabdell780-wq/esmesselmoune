# ESM — منصة Django (الوفاق الرياضي مسلمون)

## البنية
```
apps/            التطبيقات: accounts, clubs (الأكاديمية), core, matches, notifications, teams, tournaments
config/settings/ base.py (مشترك) · development.py · production.py
templates/       القوالب (clubs/, matches/, tournaments/, teams/, partials/ …)
static/          css, js, img (img/players/u15|u17 صور اللاعبين، img/staff، img/teams …)
scripts/         seed_data.py + scripts/dev/ (أدوات تطوير يدوية)
locale/          الترجمات
```

## تشغيل محلي
```bash
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate && python manage.py runserver     # يستعمل config.settings.development
```

## النشر (Render)
`build.sh` يثبّت المتطلبات ثم `collectstatic` و`migrate`. المتغيرات:
`SECRET_KEY` (إلزامي عملياً) · `DATABASE_URL` · `CLOUDINARY_URL` (لحفظ الصور المرفوعة) ·
`CSRF_TRUSTED_ORIGINS` (اختياري) · `POPULATE_SECRET` (اختياري، انظر أدناه) · `DEBUG` (لا تفعّله في الإنتاج).

## استيراد بيانات الأكاديمية
`/club/setup-league/` يحذف اللاعبين/الجوازات/الاشتراكات/الطاقم ثم يعيد استيرادهم من
`apps/clubs/fixtures/academy_data.json`. مسموح لمدير النظام فقط، أو لمن يملك `?key=<POPULATE_SECRET>`،
ويتطلب إضافة `&confirm=yes`.

## ميزات اختيارية
`requirements-optional.txt` (إزالة خلفية صور اللاعبين `rembg`: ثقيلة، غير مثبتة افتراضياً).

> ⚠️ الملف `academy_data.json` وصور اللاعبين تخص قاصرين: أبقِ المستودع **خاصاً**.

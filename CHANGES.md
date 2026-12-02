# سجل التعديلات

## أخطاء مصححة
- `clubs/views.py`: `reverse` و`json` غير مستوردين (الثاني كان يُبتلع في try/except فيضيع حفظ استمارات المنشطات/الشهادات الطبية).
- رابط `clubs:send_notification` غير مسجل → انهيار لوحة المدرب. أُضيف.
- `sw.js` و`manifest.json` و`/offline/` كانت مبرمجة وغير مربوطة (404). رُبطت.
- قالبا `send_notification` و`match_squad_form` كانا يحمّلان `crispy_forms` غير المفعّلة → استُبدلت بـ `partials/form_fields.html`.
- Django 5.1 أزال `STATICFILES_STORAGE`/`DEFAULT_FILE_STORAGE`: ضغط WhiteNoise وCloudinary كانا معطّلين → نُقلا إلى `STORAGES`.
- `SECURE_PROXY_SSL_HEADER` مفقود (حلقة تحويل HTTPS خلف Render)، و`DEBUG=True` ثابت في الإنتاج.
- `turniq_tags.subtract` معرّف مرتين (أُبقي المعتمد فعلياً).

## أمان
- `populate_league_view`: مفتاح ثابت علني + أي مستخدم مسجل يستطيع الحذف → مدير/سوبر يوزر أو `POPULATE_SECRET` + `confirm=yes`.
- طباعة استمارة التسجيل: كانت متاحة بتخمين الرقم (بيانات قاصرين) → المسجِّل نفسه (جلسة) أو موظف.
- `check-duplicate`: لا يعيد المعرّف/الاسم المخزّن للزوار.
- حذف `debug-matches` و`test-matches` العامّين. `ProcessCutoutView` يتطلب دخولاً وصلاحية وحد حجم.
- service worker لا يخزّن صفحات `/club/`.

## أداء
- context processors: تخزين مؤقت 60ث (مع إبطال عند تعديل البطولة) وتقييم كسول للإشعارات.
- `ClubPlayer.photo_url`: الخرائط انتقلت إلى `player_photos.py` (تُبنى مرة واحدة + cache للتحقق من الملفات).
- GZip، جلسات `cached_db`، اتصالات DB دائمة، خطوط Google المطلوبة فقط وغير حاجبة، Font Awesome غير حاجب، htmx `defer`.
- الصور: 29.1MB → 14.4MB (نفس الأسماء والصيغ). `requirements.txt` من ~140 حزمة إلى 12.

## تنظيف
حذف: `core/` القديم، `models.py` الجذري، 11 ملف HTML جذري (دُمج منها تحسين `photo_url`)، `teams/` الجذري،
`static/img/teams/static/`، `players/u15/u17/`، نسخ الهجرة 0018 الشاردة، صور الطاقم المكررة، `__pycache__`.
نُقلت سكربتات `scratch` إلى `scripts/dev/`. أُضيف `.gitignore` و`.env.example` و`README.md`.

## ملفات مفقودة أصلاً (تُستدعى في القوالب وغير موجودة في المشروع)
`img/anti_doping_template.png` · `img/faf_logo.png` · `img/ligue_tipaza_logo.png` ·
`images/best_xi_icon.png` · `images/mvp_icon.png` · `images/trophy_icon.png`

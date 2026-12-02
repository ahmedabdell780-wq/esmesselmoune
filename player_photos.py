"""Static player-photo lookup (name -> file) for the academy U15 / U17 squads.

Photos live in ``static/img/players/<category>/<file>`` and are matched by normalised Arabic
name, so they keep working on ephemeral hosts (Render) where database IDs change.
Everything here is computed once per process instead of on every ``photo_url`` access.
"""
import os
import re
from functools import lru_cache

from django.conf import settings

_DIACRITICS = re.compile(r'[\u064B-\u0652\u0640]')
_SEPARATORS = re.compile(r'[\s_\-]+')


def normalize_name(text):
    """Normalise Arabic spelling variants so names can be compared reliably."""
    if not text:
        return ''
    t = _DIACRITICS.sub('', str(text))
    t = re.sub('[إأآا]', 'ا', t)
    t = t.replace('ة', 'ه').replace('ى', 'ي')
    t = _SEPARATORS.sub('', t)
    return t.lower().strip()


U15_PHOTOS = {
    'عبداللاويبدرالدين': '156.jpg',
    'بدرالدينعبداللاوي': '156.jpg',
    'عبيداتمحمداكرم': '157.jpg',
    'محمداكرمعبيدات': '157.jpg',
    'عبيداتاكرم': '157.jpg',
    'اكرمعبيدات': '157.jpg',
    'عمورةمحمدضياءالدين': '158.jpg',
    'محمدضياءالدينعمورة': '158.jpg',
    'عمورةضياءالدين': '158.jpg',
    'ضياءالدينعمورة': '158.jpg',
    'عمورةانس': '159.jpg',
    'انسعمورة': '159.jpg',
    'عمروشمحمد': '160.jpg',
    'محمدعمروش': '160.jpg',
    'بلعيديعبدالحفيظ': '161.jpg',
    'عبدالحفيظبلعيدي': '161.jpg',
    'بلعيديجلوشمسالدين': '162.jpg',
    'جلولشمسالدينبلعيدي': '162.jpg',
    'بلعيديشمسالدين': '162.jpg',
    'شمسالدينبلعيدي': '162.jpg',
    'بلعيديجلو': '162.jpg',
    'جلولبلعيدي': '162.jpg',
    'بنحدوشهشام': '163.jpg',
    'هشامبنحدوش': '163.jpg',
    'شاميمحمدضياءالدين': '164.jpg',
    'محمدضياءالدينشامي': '164.jpg',
    'شاميضياءالدين': '164.jpg',
    'ضياءالدينشامي': '164.jpg',
    'حمونيوائل': '165.jpg',
    'وائلحموني': '165.jpg',
    'حساينياد': '166.jpg',
    'ايادحساين': '166.jpg',
    'رياضزكرياء': '167.jpg',
    'زكرياءرياض': '167.jpg',
    'رياضزكريا': '167.jpg',
    'زكريارياض': '167.jpg',
    'رياضانيس': '168.jpg',
    'انيسرياض': '168.jpg',
    'سداويفارس': '169.jpg',
    'فارسسداوي': '169.jpg',
    'سليمانيوسيم': '171.jpg',
    'وسيمسليماني': '171.jpg',
    'يحياويمهدي': '172.jpg',
    'مهدييحياوي': '172.jpg',
    'يمناينقيس': '173.jpg',
    'قيسيمناين': '173.jpg',
    'يمناينقيسعبدالمعين': '173.jpg',
    'قيسعبدالمعينيمناين': '173.jpg',
    'زيبوشاحمدصهيب': '174.jpg',
    'احمدصهيبزيبوش': '174.jpg',
    'زيبوشصهيب': '174.jpg',
    'صهيبزيبوش': '174.jpg',
    'زيبوشياسين': '176.jpg',
    'ياسينزيبوش': '176.jpg',
    'مسكيعبدالحق': '177.jpg',
    'عبدالحقمسكي': '177.jpg',
    'موساوييحيي': '178.jpg',
    'موساوييحيى': '178.jpg',
    'يحييموساوي': '178.jpg',
    'يحيىموساوي': '178.jpg',
}

U17_PHOTOS = {
    'أيمن نذير': '103.jpg',
    'نذير أيمن': '103.jpg',
    'إياد داهل': '15.jpg',
    'داهل إياد': '15.jpg',
    'باسل بلجيلالي': '106.jpg',
    'بلجيلالي باسل': '106.jpg',
    'رفيق لعرب': '26.jpg',
    'لعرب رفيق': '26.jpg',
    'عامر موساوي': '30.jpg',
    'موساوي عامر': '30.jpg',
    'عبد الباسط بلعيدي': '18.jpg',
    'بلعيدي عبد الباسط': '18.jpg',
    'عبد الجليل غانم': '12.jpg',
    'غانم عبد الجليل': '12.jpg',
    'عبد الجليل مسيلتي': '107.jpg',
    'مسيلتي عبد الجليل': '107.jpg',
    'عبد الرؤوف عشودة': '33.jpg',
    'عشودة عبد الرؤوف': '33.jpg',
    'عبد الرزاق جدوّر': '101.jpg',
    'جدوّر عبد الرزاق': '101.jpg',
    'عبد الرزاق جدور': '101.jpg',
    'جدور عبد الرزاق': '101.jpg',
    'عبد الصمد مختاري': '108.jpg',
    'مختاري عبد الصمد': '108.jpg',
    'عبد العالي بوحدي': '6.jpg',
    'بوحدي عبد العالي': '6.jpg',
    'عبد المالك بن سعيداني': '99.jpg',
    'بن سعيداني عبد المالك': '99.jpg',
    'عبد المالك صبان': '28.jpg',
    'صبان عبد المالك': '28.jpg',
    'عبد النور عمروش': '105.jpg',
    'عمروش عبد النور': '105.jpg',
    'محمد أمين شرفاوي': '17.jpg',
    'شرفاوي محمد أمين': '17.jpg',
    'محمد أمين عماري': '104.jpg',
    'عماري محمد أمين': '104.jpg',
    'محمد حدوش': '31.jpg',
    'حدوش محمد': '31.jpg',
    'محمد شريف جدوّر': '21.jpg',
    'جدوّر محمد شريف': '21.jpg',
    'محمد شريف جدور': '21.jpg',
    'جدور محمد شريف': '21.jpg',
    'محمد عشودة': '14.jpg',
    'عشودة محمد': '14.jpg',
    'يحيى عبداللاوي': '9.jpg',
    'عبداللاوي يحيى': '9.jpg',
    'يحيى عبد اللاوي': '9.jpg',
    'عبد اللاوي يحيى': '9.jpg',
}

# normalised once, at import time
_NORMALISED = {
    'U15': {normalize_name(k): v for k, v in U15_PHOTOS.items()},
    'U17': {normalize_name(k): v for k, v in U17_PHOTOS.items()},
}


@lru_cache(maxsize=2048)
def photo_file_for_name(category, first_name, last_name):
    """Return the photo filename for a player of U15/U17, or None."""
    name_map = _NORMALISED.get(category)
    if not name_map:
        return None
    c1 = normalize_name(f'{first_name}{last_name}')
    c2 = normalize_name(f'{last_name}{first_name}')
    found = name_map.get(c1) or name_map.get(c2)
    if found:
        return found
    for key, value in name_map.items():
        if key == c1 or key == c2 or (len(key) >= 6 and (key in c1 or key in c2 or c1 in key or c2 in key)):
            return value
    return None


@lru_cache(maxsize=4096)
def static_photo_exists(*parts):
    """Cached existence check for static/img/players/<parts...>."""
    return os.path.exists(os.path.join(settings.BASE_DIR, 'static', 'img', 'players', *parts))

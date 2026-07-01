# ==========================================
# prompts.py (OPTIMIZED - LOW TOKEN VERSION)
# ==========================================

import re

ARTICLE = ["چکیده", "مقدمه", "بیان مسئله", "اهمیت موضوع", "پیشینه تحقیق",
           "مبانی نظری", "روش تحقیق", "یافته‌ها", "بحث", "نتیجه‌گیری", "پیشنهادها", "منابع"]

PROPOSAL = ["عنوان انگلیسی و کلیدواژه‌ها", "بیان مسئله", "اهمیت و ضرورت انجام پژوهش",
            "مرور ادبیات و سوابق", "جنبه جدید بودن و نوآوری", "اهداف مشخص پژوهش",
            "بهره‌وران", "سوال‌ها و فرضیه‌های پژوهش", "تعاریف نظری و عملیاتی متغیرها",
            "روش‌شناسی پژوهش", "ضوابط اخلاقی", "فهرست منابع", "زمان‌بندی پژوهش"]

THESIS = ["فصل اول: کلیات تحقیق", "فصل دوم: مبانی نظری", "فصل سوم: روش تحقیق",
          "فصل چهارم: تجزیه و تحلیل", "فصل پنجم: نتیجه‌گیری و پیشنهادها", "منابع"]

BOOK = ["مقدمه", "فصل اول", "فصل دوم", "فصل سوم", "فصل چهارم", "جمع‌بندی"]
REPORT = ["مقدمه", "شرح موضوع", "تحلیل", "نتیجه‌گیری", "پیشنهاد"]

CUSTOM_STRUCTURE = []
CUSTOM_STRUCTURE_WITH_NUMBERS = []

OUTLINES = {
    "مقاله": ARTICLE, "پروپوزال": PROPOSAL, "پایان نامه": THESIS,
    "کتاب": BOOK, "گزارش": REPORT, "ساختار دلخواه": CUSTOM_STRUCTURE
}

STRUCTURE_MODE = "auto"
REFERENCE_MODE = "auto"
SECTIONS_FOR_USER_REFERENCES = "all"
PAUSE_ENABLED = False
PAUSE_EVERY_N_SECTIONS = 3
PAUSE_DURATION_MINUTES = 5

NUMBERED_SECTIONS = [
    "فصل اول: کلیات تحقیق", "فصل دوم: مبانی نظری", "فصل سوم: روش تحقیق",
    "فصل چهارم: تجزیه و تحلیل", "فصل پنجم: نتیجه‌گیری و پیشنهادها",
    "فصل اول", "فصل دوم", "فصل سوم", "فصل چهارم",
]

SECTIONS_WITH_REFERENCES = [
    "بیان مسئله", "مرور ادبیات و سوابق", "پیشینه تحقیق", "مبانی نظری", "فصل دوم: مبانی نظری",
]

LONG_SECTIONS = {
    "بیان مسئله": ["مقدمه و معرفی مسئله", "تشریح جنبه‌های مجهول و مبهم",
                "متغیرهای اصلی پژوهش", "سوال کلی پژوهش و هدف"],
    "مرور ادبیات و سوابق": ["تحقیقات داخلی", "تحقیقات خارجی", "جمع‌بندی و شکاف پژوهشی"],
    "تعاریف نظری و عملیاتی متغیرها": ["تعریف شرط تنصیف و حقوق موضوعه",
                                "تعریف بررسی تطبیقی و حقوق زوجین", "تعریف تفاوت‌ها و مشابهت‌ها"],
    "روش‌شناسی پژوهش": ["شرح کامل روش پژوهش", "متغیرهای پژوهش",
                  "جامعه آماری و نمونه‌گیری", "روش‌های گردآوری داده‌ها",
                  "روش اجرا", "روش‌های تجزیه و تحلیل داده‌ها"]
}

# ==========================================
# ✅ تنظیمات بهینه‌سازی توکن
# ==========================================

MAX_REFERENCES_PER_LANGUAGE = 20  # حداکثر تعداد منابع هر زبان
MAX_PREVIOUS_CHARS = 400         # حداکثر کاراکتر متن قبلی

# ==========================================
# سیستم مدیریت منابع کاربر
# ==========================================

USER_REFERENCES = {"persian": [], "english": [], "raw_text": ""}


def parse_user_references(text):
    if not text or not text.strip():
        return {"persian": [], "english": []}
    persian_refs, english_refs = [], []
    lines = text.strip().split('\n')
    current_section = None
    for line in lines:
        line = line.strip()
        if not line:
            continue
        line = re.sub(r'^\d+[\.\-\)]\s*', '', line).strip()
        line = re.sub(r'^[-•*]\s*', '', line).strip()
        if not line:
            continue
        if any(kw in line for kw in ["منابع فارسی", "منابع ایرانی", "فارسی:", "منابع داخلی"]):
            current_section = "persian"
            continue
        elif any(kw in line.lower() for kw in ["منابع انگلیسی", "منابع لاتین", "english", "منابع خارجی"]):
            current_section = "english"
            continue
        if current_section == "persian":
            persian_refs.append(line)
        elif current_section == "english":
            english_refs.append(line)
        else:
            latin_count = len(re.findall(r'[A-Za-z]', line))
            persian_count = len(re.findall(r'[\u0600-\u06FF]', line))
            if latin_count > persian_count:
                english_refs.append(line)
            else:
                persian_refs.append(line)
    return {"persian": persian_refs, "english": english_refs}


def set_user_references(text):
    global USER_REFERENCES
    parsed = parse_user_references(text)
    USER_REFERENCES["persian"] = parsed["persian"]
    USER_REFERENCES["english"] = parsed["english"]
    USER_REFERENCES["raw_text"] = text


def get_user_references():
    return USER_REFERENCES


def clear_user_references():
    global USER_REFERENCES
    USER_REFERENCES = {"persian": [], "english": [], "raw_text": ""}


def has_user_references():
    return get_reference_mode() == "custom" and (
        len(USER_REFERENCES["persian"]) > 0 or len(USER_REFERENCES["english"]) > 0
    )


def get_user_references_count():
    return len(USER_REFERENCES["persian"]) + len(USER_REFERENCES["english"])


def extract_author_year(reference):
    fa_match = re.search(r'([\u0600-\u06FF]+)[\s،,]+[\u0600-\u06FF\s]*[\(\（]?\s*(\d{4})\s*[\)\）]?', reference)
    if fa_match:
        return fa_match.group(1), fa_match.group(2)
    en_match = re.search(r'([A-Za-z]+)[\s,]+[A-Za-z\.\s]*[\(\（]?\s*(\d{4})\s*[\)\）]?', reference)
    if en_match:
        return en_match.group(1), en_match.group(2)
    return None, None


def build_user_references_context():
    """نسخه بهینه‌شده - محدود به MAX_REFERENCES_PER_LANGUAGE منبع"""
    if not has_user_references():
        return ""
    
    lines = ["منابع کاربر (الزامی):"]
    
    if USER_REFERENCES["persian"]:
        lines.append("فارسی:")
        for i, ref in enumerate(USER_REFERENCES["persian"][:MAX_REFERENCES_PER_LANGUAGE], 1):
            author, year = extract_author_year(ref)
            if author and year:
                lines.append(f"{i}. ({author}، {year}) - {ref[:80]}")
            else:
                lines.append(f"{i}. {ref[:100]}")
    
    if USER_REFERENCES["english"]:
        lines.append("انگلیسی:")
        for i, ref in enumerate(USER_REFERENCES["english"][:MAX_REFERENCES_PER_LANGUAGE], 1):
            author, year = extract_author_year(ref)
            if author and year:
                lines.append(f"{i}. ({author}، {year}) - {ref[:80]}")
            else:
                lines.append(f"{i}. {ref[:100]}")
    
    lines.append("❌ فقط از این منابع استفاده کن. منبع جعلی نساز.")
    return "\n".join(lines)


def build_references_list_section():
    if not has_user_references():
        return None
    lines = []
    if USER_REFERENCES["persian"]:
        lines.append("منابع فارسی")
        for ref in sorted(USER_REFERENCES["persian"]):
            lines.append(f"- {ref}")
    if USER_REFERENCES["english"]:
        lines.append("منابع انگلیسی")
        for ref in sorted(USER_REFERENCES["english"]):
            lines.append(f"- {ref}")
    return "\n".join(lines)


# ==========================================
# مدیریت حالت‌ها
# ==========================================

def set_structure_mode(mode):
    global STRUCTURE_MODE
    if mode in ["auto", "custom"]:
        STRUCTURE_MODE = mode


def get_structure_mode():
    return STRUCTURE_MODE


def set_reference_mode(mode):
    global REFERENCE_MODE
    if mode in ["auto", "custom"]:
        REFERENCE_MODE = mode


def get_reference_mode():
    return REFERENCE_MODE


def set_sections_for_user_references(value):
    global SECTIONS_FOR_USER_REFERENCES
    SECTIONS_FOR_USER_REFERENCES = value


def get_sections_for_user_references():
    return SECTIONS_FOR_USER_REFERENCES


def should_use_user_references(section):
    if not has_user_references():
        return False
    if SECTIONS_FOR_USER_REFERENCES == "all":
        return needs_references(section)
    elif SECTIONS_FOR_USER_REFERENCES == "none":
        return False
    elif isinstance(SECTIONS_FOR_USER_REFERENCES, list):
        return section in SECTIONS_FOR_USER_REFERENCES
    return False


def set_pause_settings(enabled, every_n, duration_minutes):
    global PAUSE_ENABLED, PAUSE_EVERY_N_SECTIONS, PAUSE_DURATION_MINUTES
    PAUSE_ENABLED = enabled
    PAUSE_EVERY_N_SECTIONS = every_n
    PAUSE_DURATION_MINUTES = duration_minutes


def get_pause_settings():
    return {"enabled": PAUSE_ENABLED, "every_n": PAUSE_EVERY_N_SECTIONS, "duration_minutes": PAUSE_DURATION_MINUTES}


def should_pause_at_section(section_index):
    if not PAUSE_ENABLED or PAUSE_EVERY_N_SECTIONS <= 0:
        return False
    return section_index > 0 and section_index % PAUSE_EVERY_N_SECTIONS == 0


# ==========================================
# مدیریت ساختار سفارشی
# ==========================================

def parse_custom_structure_with_numbers(text):
    if not text or not text.strip():
        return []
    lines = text.strip().split('\n')
    structure = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        number = None
        title = line
        patterns = [
            (r'^(\d+)\s*[-\.]\s*(.+)', 'number'),
            (r'^(\d+)\s*:\s*(.+)', 'number'),
            (r'^\((\d+)\)\s*(.+)', 'number'),
            (r'^(\d+-\d+)\s+[-\.]?\s*(.+)', 'chapter'),
            (r'^(\d+\.\d+)\s+[-\.]?\s*(.+)', 'chapter'),
            (r'^([الفبپتثجچحخدرزسشصضطظعغفقکگلمنوهی])\s*[\)\-\.]\s*(.+)', 'letter'),
        ]
        for pattern, ptype in patterns:
            match = re.match(pattern, line)
            if match:
                number = match.group(1)
                title = match.group(2).strip()
                break
        title = re.sub(r'^[-•*]\s*', '', title).strip()
        if title:
            structure.append({"number": number, "title": title})
    return structure


def set_custom_structure(structure_list):
    global CUSTOM_STRUCTURE, CUSTOM_STRUCTURE_WITH_NUMBERS
    CUSTOM_STRUCTURE_WITH_NUMBERS = structure_list
    CUSTOM_STRUCTURE = [item["title"] for item in structure_list]
    OUTLINES["ساختار دلخواه"] = CUSTOM_STRUCTURE


def get_custom_structure():
    return CUSTOM_STRUCTURE


def get_custom_structure_with_numbers():
    return CUSTOM_STRUCTURE_WITH_NUMBERS


def get_section_number(section):
    for item in CUSTOM_STRUCTURE_WITH_NUMBERS:
        if item["title"] == section:
            return item.get("number")
    return None


def has_custom_numbering():
    return any(item.get("number") is not None for item in CUSTOM_STRUCTURE_WITH_NUMBERS)


def get_custom_numbering_instruction():
    """نسخه کوتاه‌شده"""
    if not has_custom_numbering():
        return ""
    lines = ["شماره‌گذاری طبق ساختار کاربر:"]
    for item in CUSTOM_STRUCTURE_WITH_NUMBERS[:15]:  # محدود به 15 بخش
        if item.get("number"):
            lines.append(f"{item['number']} - {item['title']}")
        else:
            lines.append(item["title"])
    return "\n".join(lines)


# ==========================================
# ✅ پرامپت‌های بسیار کوتاه‌شده
# ==========================================

SECTION_PROMPTS = {
    "عنوان انگلیسی و کلیدواژه‌ها": "عنوان انگلیسی + 5 کلیدواژه فارسی + 5 انگلیسی. بدون رفرنس.",
    "چکیده": "200-300 کلمه، یک پاراگراف، بدون رفرنس.",
    "مقدمه": "3+ پاراگراف، بدون رفرنس.",
    "بیان مسئله": "رفرنس‌دهی قوی، 1500+ کلمه.",
    "اهمیت و ضرورت انجام پژوهش": "یک پاراگراف 250-350 کلمه.",
    "مرور ادبیات و سوابق": "هر مطالعه در پاراگراف جدا. 5+ داخلی و 5+ خارجی.",
    "جنبه جدید بودن و نوآوری": "یک پاراگراف 200-300 کلمه.",
    "اهداف مشخص پژوهش": "هدف اصلی + اهداف فرعی شماره‌دار.",
    "بهره‌وران": "یک پاراگراف 100-150 کلمه.",
    "سوال‌ها و فرضیه‌های پژوهش": "سوال اصلی + فرعی + فرضیه اصلی + فرعی.",
    "تعاریف نظری و عملیاتی متغیرها": "هر متغیر با شماره + تعریف مفهومی + عملیاتی.",
    "روش‌شناسی پژوهش": "زیربخش با حروف فارسی (الف، ب، پ...).",
    "ضوابط اخلاقی": "یک پاراگراف 100-150 کلمه.",
    "فهرست منابع": "فارسی سپس انگلیسی، APA.",
    "زمان‌بندی پژوهش": "فقط جدول 6 ماهه.",
    "اهمیت موضوع": "بدون رفرنس.",
    "پیشینه تحقیق": "رفرنس‌دهی کامل.",
    "مبانی نظری": "رفرنس‌دهی کامل.",
    "روش تحقیق": "بدون رفرنس.",
    "یافته‌ها": "بدون رفرنس.",
    "بحث": "بدون رفرنس.",
    "نتیجه‌گیری": "بدون رفرنس.",
    "پیشنهادها": "بدون رفرنس.",
    "منابع": "فارسی سپس لاتین، APA.",
    "فصل اول: کلیات تحقیق": "شماره‌گذاری 1-1، 1-2.",
    "فصل دوم: مبانی نظری": "شماره‌گذاری 2-1، 2-2. رفرنس‌دار.",
    "فصل سوم: روش تحقیق": "شماره‌گذاری 3-1، 3-2.",
    "فصل چهارم: تجزیه و تحلیل": "شماره‌گذاری 4-1، 4-2.",
    "فصل پنجم: نتیجه‌گیری و پیشنهادها": "شماره‌گذاری 5-1، 5-2.",
    "فصل اول": "شماره‌گذاری.",
    "فصل دوم": "شماره‌گذاری.",
    "فصل سوم": "شماره‌گذاری.",
    "فصل چهارم": "شماره‌گذاری.",
    "جمع‌بندی": "شماره‌گذاری.",
    "شرح موضوع": "بدون رفرنس.",
    "تحلیل": "بدون رفرنس.",
    "پیشنهاد": "بدون رفرنس.",
}

DEFAULT_SECTION_PROMPT = "محتوای علمی و منسجم تولید کن."

# ✅ SYSTEM_PROMPT بسیار کوتاه‌شده
SYSTEM_PROMPT = """نویسنده دانشگاهی هستی. قوانین:
1- فقط متن نهایی.
2- بدون توضیح، تگ think.
3- علمی، آکادمیک، روان.
4- 3+ پاراگراف (مگر خلاف ذکر شود).
5- ❌ عنوان بخش را ننویس. سیستم خودکار نمایش می‌دهد.
6- مستقیماً با اولین پاراگراف شروع کن.
7- لاتین به فارسی: (ییلماز، 2019)"""


def get_section_parts(section):
    return LONG_SECTIONS.get(section, None)


def needs_references(section):
    return section in SECTIONS_WITH_REFERENCES


def parse_custom_structure(text):
    structure = parse_custom_structure_with_numbers(text)
    return [item["title"] for item in structure]


def is_long_section(section):
    return section in LONG_SECTIONS


def get_total_parts(section):
    parts = get_section_parts(section)
    return len(parts) if parts else 1


def section_has_references(section):
    return needs_references(section)


# ==========================================
# ✅ build_prompt بهینه‌شده - کاهش چشمگیر توکن
# ==========================================

def build_prompt(topic, doc_type, section, previous, part=None, total_parts=None):
    section_prompt = SECTION_PROMPTS.get(section, DEFAULT_SECTION_PROMPT)
    
    # شماره‌گذاری
    if get_structure_mode() == "custom" and has_custom_numbering():
        numbering_rules = get_custom_numbering_instruction()
    elif section in NUMBERED_SECTIONS:
        numbering_rules = "شماره‌گذاری: 1.1، 1.2، 2.1"
    else:
        numbering_rules = "بدون شماره‌گذاری."

    # رفرنس‌دهی
    use_user_refs = should_use_user_references(section)
    
    if use_user_refs:
        reference_rules = "✅ رفرنس از منابع کاربر. ❌ منبع جعلی ممنوع. فرمت: (نویسنده، سال). لاتین به فارسی."
    elif needs_references(section) and get_reference_mode() == "auto":
        reference_rules = "✅ رفرنس معتبر. ❌ منبع جعلی ممنوع. فرمت: (نویسنده، سال). لاتین به فارسی."
    else:
        reference_rules = "❌ بدون رفرنس."

    # منابع کاربر
    user_refs_context = ""
    if use_user_refs:
        user_refs_context = build_user_references_context()

    # بخش‌های طولانی
    part_instruction = ""
    if part is not None and total_parts is not None:
        parts = get_section_parts(section)
        if parts and part <= len(parts):
            current_part_title = parts[part - 1]
            part_instruction = f"قسمت {part}/{total_parts}: {current_part_title}"

    # مدیریت بخش منابع
    references_section_override = ""
    if section in ["فهرست منابع", "منابع"] and use_user_refs:
        refs_list = build_references_list_section()
        if refs_list:
            references_section_override = f"فهرست منابع:\n{refs_list}"

    # ✅ کاهش متن قبلی
    prev_text = previous[-MAX_PREVIOUS_CHARS:] if previous else ""

    return f"""{SYSTEM_PROMPT}

موضوع: {topic}
نوع: {doc_type}
بخش: {section}

دستورالعمل: {section_prompt}
شماره‌گذاری: {numbering_rules}
رفرنس: {reference_rules}

{user_refs_context}
{part_instruction}
{references_section_override}

متن قبلی: {prev_text}

وظیفه: محتوای "{section}" را تولید کن. ❌ عنوان را ننویس. مستقیماً با محتوا شروع کن."""


def generate_long_section_in_parts(topic, doc_type, section, previous_texts=None):
    parts = get_section_parts(section)
    if not parts:
        return [build_prompt(topic, doc_type, section, previous_texts or "")]
    
    prompts = []
    total_parts = len(parts)
    
    for i in range(total_parts):
        part_num = i + 1
        prompt = build_prompt(
            topic=topic, doc_type=doc_type, section=section,
            previous=previous_texts or "",
            part=part_num, total_parts=total_parts
        )
        prompts.append(prompt)
    
    return prompts
# ==========================================
# config.py - تنظیمات اصلی پروژه (نسخه گروهی)
# ==========================================

from pathlib import Path
import os

# ==========================================
# ✅ مدیریت هوشمند API Key
# ==========================================

def _load_api_key():
    """
    بارگذاری API key از منابع مختلف به ترتیب اولویت:
    1. Streamlit secrets (برای استقرار روی وب)
    2. Environment variables (برای توسعه محلی)
    3. مقدار خالی (کاربر باید API key شخصی وارد کند)
    """
    # تلاش ۱: خواندن از Streamlit secrets
    try:
        import streamlit as st
        if hasattr(st, 'secrets') and "GROQ_API_KEY" in st.secrets:
            key = st.secrets["GROQ_API_KEY"]
            if key and key.strip():
                return key.strip()
    except Exception:
        pass
    
    # تلاش ۲: خواندن از environment variables
    env_key = os.getenv("GROQ_API_KEY", "")
    if env_key and env_key.strip():
        return env_key.strip()
    
    # تلاش ۳: مقدار خالی
    return ""


# API key پیش‌فرض
API_KEY = _load_api_key()

if not API_KEY:
    print("⚠️ هشدار: API key پیش‌فرض تنظیم نشده است.")

# ==========================================
# ✅ تنظیمات API Provider
# ==========================================

API_PROVIDER = "groq"
API_BASE_URL = "https://api.groq.com/openai/v1/chat/completions"

# ==========================================
# ✅ مدل‌های موجود (به ترتیب اولویت)
# ==========================================

MODELS = {
    "Qwen 3 32B": "qwen/qwen3-32b",
    "Llama 3.3 70B": "llama-3.3-70b-versatile",
    "GPT OSS 120B": "openai/gpt-oss-120b",
    "GPT OSS 20B": "openai/gpt-oss-20b",
    "Qwen 3.6 27B": "qwen/qwen3.6-27b",
    "Llama 4 Scout": "meta-llama/llama-4-scout-17b-16e-instruct",
    "Mixtral 8x7B": "mixtral-8x7b-32768",
    "Gemma 2 9B": "gemma2-9b-it",
}

DEFAULT_MODEL = "qwen/qwen3-32b"

# ==========================================
# ✅ تنظیمات تولید متن (بهینه‌شده برای گروهی)
# ==========================================

TEMPERATURE = 0.4
TOP_P = 0.9

# ⚠️ مهم: افزایش MAX_TOKENS برای تولید گروهی
# چون هر درخواست شامل ۳ بخش است، به توکن بیشتری نیاز داریم
MAX_TOKENS = 8000  # افزایش از 3000 به 8000

# ✅ مهم برای جلوگیری از خطای 413 (محدودیت توکن)
MAX_CONTEXT_TOKENS = 2000  # افزایش برای حفظ انسجام بین گروه‌ها

# تنظیمات Retry
MAX_RETRIES = 3
RETRY_DELAY_BASE = 5  # ثانیه

# ==========================================
# ✅ تنظیمات معماری گروهی (جدید)
# ==========================================

# تعداد بخش‌ها در هر گروه
GROUP_SIZE = 3

# حداکثر تعداد گروه‌ها در هر نوبت (برای API پیش‌فرض)
MAX_GROUPS_PER_SESSION = 2

# جداکننده بین بخش‌ها در پاسخ مدل
SECTION_SEPARATOR = "### SECTION_BREAK ###"

# حداکثر طول previous_text برای حفظ انسجام
MAX_PREVIOUS_TEXT_LENGTH = 2000

# حداکثر طول منابع برای ارسال در پرامپت
MAX_REFERENCES_LENGTH = 2000

# ==========================================
# ✅ تنظیمات محدودیت روزانه (API پیش‌فرض)
# ==========================================

DAILY_LIMIT_DEFAULT = 3  # محدودیت روزانه برای API پیش‌فرض (گروه)
DAILY_LIMIT_PERSONAL = -1  # بدون محدودیت برای API شخصی (-1 = نامحدود)

# ==========================================
# ✅ تنظیمات ذخیره‌سازی (سازگار با Hugging Face)
# ==========================================

# تشخیص محیط اجرا
IS_HUGGINGFACE = os.path.exists('/tmp') and not os.path.exists('C:\\')

# مسیر پوشه خروجی
if IS_HUGGINGFACE:
    # در Hugging Face Spaces از /tmp استفاده می‌کنیم
    OUTPUT_FOLDER = Path('/tmp') / "payapro_output"
    LOG_FOLDER = Path('/tmp') / "payapro_logs"
    STORAGE_FOLDER = Path('/tmp') / "payapro_storage"
else:
    # در محیط محلی از مسیرهای عادی استفاده می‌کنیم
    OUTPUT_FOLDER = Path("Output")
    LOG_FOLDER = Path("Logs")
    STORAGE_FOLDER = Path("storage")

# ایجاد پوشه‌ها
OUTPUT_FOLDER.mkdir(exist_ok=True, parents=True)
LOG_FOLDER.mkdir(exist_ok=True, parents=True)
STORAGE_FOLDER.mkdir(exist_ok=True, parents=True)

AUTOSAVE = True
AUTOSAVE_INTERVAL = 30  # ثانیه

# ==========================================
# ✅ تنظیمات توقف خودکار (Pause)
# ==========================================

PAUSE_ENABLED_DEFAULT = False
PAUSE_EVERY_N_SECTIONS_DEFAULT = 3
PAUSE_DURATION_MINUTES_DEFAULT = 5

# ==========================================
# ✅ تنظیمات فایل و مسیرها
# ==========================================

SECRETS_FILE = Path(".streamlit/secrets.toml")
STREAMLIT_CONFIG_FILE = Path(".streamlit/config.toml")
REQUIREMENTS_FILE = Path("requirements.txt")

# ==========================================
# ✅ تنظیمات امنیتی
# ==========================================

MAX_API_KEY_LENGTH = 200
MIN_API_KEY_LENGTH = 20
GROQ_API_KEY_PATTERN = r"^gsk_[A-Za-z0-9]{40,}$"

# ==========================================
# ✅ توابع کمکی
# ==========================================

def is_api_key_valid(api_key: str) -> bool:
    """بررسی اعتبار API key"""
    if not api_key or not api_key.strip():
        return False
    
    api_key = api_key.strip()
    
    if len(api_key) < MIN_API_KEY_LENGTH:
        return False
    
    if len(api_key) > MAX_API_KEY_LENGTH:
        return False
    
    import re
    if api_key.startswith("gsk_"):
        return bool(re.match(GROQ_API_KEY_PATTERN, api_key))
    
    return True


def get_model_display_name(model_id: str) -> str:
    """دریافت نام نمایشی مدل بر اساس ID"""
    for name, mid in MODELS.items():
        if mid == model_id:
            return name
    return model_id


def has_default_api_key() -> bool:
    """بررسی اینکه آیا API key پیش‌فرض تنظیم شده است"""
    return bool(API_KEY and API_KEY.strip())


def get_output_folder() -> Path:
    """دریافت مسیر پوشه خروجی (سازگار با محیط‌های مختلف)"""
    return OUTPUT_FOLDER


def is_huggingface_environment() -> bool:
    """بررسی اینکه آیا در Hugging Face Spaces اجرا می‌شویم"""
    return IS_HUGGINGFACE


# ==========================================
# ✅ اطلاعات نسخه و پروژه
# ==========================================

APP_NAME = "پایاپرو"
APP_VERSION = "2.0.0"  # افزایش نسخه به دلیل تغییر معماری
APP_DESCRIPTION = "سامانه هوشمند تولید خودکار متون آکادمیک (نسخه گروهی)"
APP_AUTHOR = "Persian AI Writer Team"

# ==========================================
# ✅ تنظیمات لاگ
# ==========================================

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# ==========================================
# ✅ چاپ اطلاعات در شروع (برای دیباگ)
# ==========================================

if __name__ == "__main__":
    print("=" * 60)
    print(f"🚀 {APP_NAME} v{APP_VERSION}")
    print(f"📝 {APP_DESCRIPTION}")
    print("=" * 60)
    print(f"✅ API Provider: {API_PROVIDER}")
    print(f"✅ Default Model: {DEFAULT_MODEL}")
    print(f"✅ API Key Status: {'✅ تنظیم شده' if has_default_api_key() else '❌ تنظیم نشده'}")
    print(f"✅ Environment: {'Hugging Face' if IS_HUGGINGFACE else 'Local'}")
    print(f"✅ Output Folder: {OUTPUT_FOLDER}")
    print(f"✅ Group Size: {GROUP_SIZE} بخش")
    print(f"✅ Max Groups per Session: {MAX_GROUPS_PER_SESSION}")
    print(f"✅ Max Tokens: {MAX_TOKENS}")
    print(f"✅ Max Context Tokens: {MAX_CONTEXT_TOKENS}")
    print(f"✅ Temperature: {TEMPERATURE}")
    print("=" * 60)
    print("\n📚 مدل‌های موجود:")
    for name, model_id in MODELS.items():
        print(f"   • {name}: {model_id}")
    print("=" * 60)
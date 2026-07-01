# ==========================================
# config.py - تنظیمات اصلی پروژه (Streamlit Version)
# ==========================================

from pathlib import Path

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
    import os
    env_key = os.getenv("GROQ_API_KEY", "")
    if env_key and env_key.strip():
        return env_key.strip()
    
    # تلاش ۳: مقدار خالی (کاربر باید API key شخصی وارد کند)
    return ""


# API key پیش‌فرض (از secrets.toml یا environment)
API_KEY = _load_api_key()

# بررسی وضعیت API key
if not API_KEY:
    print("⚠️ هشدار: API key پیش‌فرض تنظیم نشده است.")
    print("   کاربران باید API key شخصی خود را وارد کنند.")
    print("   برای تنظیم API key پیش‌فرض:")
    print("   1. فایل .streamlit/secrets.toml را ایجاد کنید")
    print("   2. مقدار GROQ_API_KEY را اضافه کنید")

# ==========================================
# ✅ تنظیمات API Provider
# ==========================================

API_PROVIDER = "groq"
API_BASE_URL = "https://api.groq.com/openai/v1/chat/completions"

# ==========================================
# ✅ مدل‌های موجود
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
# ✅ تنظیمات تولید متن
# ==========================================

TEMPERATURE = 0.4
MAX_TOKENS = 3000
TOP_P = 0.9

# ✅ مهم برای جلوگیری از خطای 413 (محدودیت توکن)
MAX_CONTEXT_TOKENS = 1200

# تنظیمات Retry
MAX_RETRIES = 3
RETRY_DELAY_BASE = 5  # ثانیه

# ==========================================
# ✅ تنظیمات محدودیت روزانه (API پیش‌فرض)
# ==========================================

DAILY_LIMIT_DEFAULT = 3  # محدودیت روزانه برای API پیش‌فرض
DAILY_LIMIT_PERSONAL = -1  # بدون محدودیت برای API شخصی (-1 = نامحدود)

# ==========================================
# ✅ تنظیمات ذخیره‌سازی
# ==========================================

OUTPUT_FOLDER = Path("Output")
OUTPUT_FOLDER.mkdir(exist_ok=True)

LOG_FOLDER = Path("Logs")
LOG_FOLDER.mkdir(exist_ok=True)

STORAGE_FOLDER = Path("storage")
STORAGE_FOLDER.mkdir(exist_ok=True)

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

# مسیر فایل secrets.toml
SECRETS_FILE = Path(".streamlit/secrets.toml")

# مسیر فایل config.toml
STREAMLIT_CONFIG_FILE = Path(".streamlit/config.toml")

# مسیر فایل requirements.txt
REQUIREMENTS_FILE = Path("requirements.txt")

# ==========================================
# ✅ تنظیمات امنیتی
# ==========================================

# حداکثر طول API key مجاز
MAX_API_KEY_LENGTH = 200

# حداقل طول API key مجاز
MIN_API_KEY_LENGTH = 20

# الگوی معتبر برای API key Groq
GROQ_API_KEY_PATTERN = r"^gsk_[A-Za-z0-9]{40,}$"

# ==========================================
# ✅ توابع کمکی
# ==========================================

def is_api_key_valid(api_key: str) -> bool:
    """
    بررسی اعتبار API key
    
    Args:
        api_key: API key برای بررسی
    
    Returns:
        bool: True اگر معتبر باشد
    """
    if not api_key or not api_key.strip():
        return False
    
    api_key = api_key.strip()
    
    # بررسی طول
    if len(api_key) < MIN_API_KEY_LENGTH:
        return False
    
    if len(api_key) > MAX_API_KEY_LENGTH:
        return False
    
    # بررسی الگوی Groq
    import re
    if api_key.startswith("gsk_"):
        return bool(re.match(GROQ_API_KEY_PATTERN, api_key))
    
    # برای سایر provider ها، فقط طول را بررسی کن
    return True


def get_model_display_name(model_id: str) -> str:
    """
    دریافت نام نمایشی مدل بر اساس ID
    
    Args:
        model_id: شناسه مدل
    
    Returns:
        str: نام نمایشی مدل
    """
    for name, mid in MODELS.items():
        if mid == model_id:
            return name
    return model_id


def has_default_api_key() -> bool:
    """
    بررسی اینکه آیا API key پیش‌فرض تنظیم شده است
    
    Returns:
        bool: True اگر API key پیش‌فرض موجود باشد
    """
    return bool(API_KEY and API_KEY.strip())


# ==========================================
# ✅ اطلاعات نسخه و پروژه
# ==========================================

APP_NAME = "پایاپرو"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "سامانه هوشمند تولید خودکار متون آکادمیک"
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
    print(f"✅ Daily Limit (Default): {DAILY_LIMIT_DEFAULT} درخواست")
    print(f"✅ Daily Limit (Personal): نامحدود")
    print(f"✅ Max Context Tokens: {MAX_CONTEXT_TOKENS}")
    print(f"✅ Temperature: {TEMPERATURE}")
    print(f"✅ Max Tokens: {MAX_TOKENS}")
    print("=" * 60)
    print("\n📚 مدل‌های موجود:")
    for name, model_id in MODELS.items():
        print(f"   • {name}: {model_id}")
    print("=" * 60)
# ==========================================
# app.py - Persian AI Writer PRO (3-SECTION LIMIT)
# ==========================================

import streamlit as st
import time
import os
from datetime import datetime, date

# وارد کردن ماژول‌های پروژه
from generator import AIGenerator
from document import DocumentManager
from prompts import (
    OUTLINES, build_prompt, is_long_section, generate_long_section_in_parts,
    get_structure_mode, set_structure_mode, get_custom_structure,
    get_custom_structure_with_numbers, set_custom_structure,
    parse_custom_structure_with_numbers, has_custom_numbering,
    set_reference_mode, get_reference_mode,
    set_user_references, get_user_references, has_user_references,
    get_user_references_count, parse_user_references,
    set_sections_for_user_references, get_sections_for_user_references,
    should_use_user_references, SECTIONS_WITH_REFERENCES,
    set_pause_settings, get_pause_settings, should_pause_at_section
)

# ==========================================
# تنظیمات صفحه
# ==========================================

st.set_page_config(
    page_title="پایاپرو - سامانه هوشمند پژوهش",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# ️ تنظیمات محدودیت API (تغییر یافته)
# ==========================================

SECTIONS_PER_SESSION = 3  # ✅ حداکثر ۳ بخش در هر بار نگارش
DAILY_LIMIT_DEFAULT = 3   # برای سازگاری با کد قبلی

# ==========================================
# CSS سفارشی
# ==========================================

st.markdown("""
<style>
    .stApp { direction: rtl; }
    .main-header {
        font-size: 2.5rem; color: #2c3e50;
        text-align: center; margin-bottom: 1rem; font-weight: bold;
    }
    .sub-header {
        font-size: 1.2rem; color: #7f8c8d;
        text-align: center; margin-bottom: 2rem;
    }
    .section-title {
        font-size: 1.5rem; font-weight: bold; color: #2c3e50;
        border-bottom: 3px solid #3498db;
        padding-bottom: 0.5rem; margin-top: 1.5rem;
    }
    .section-box {
        background: #f8f9fa; padding: 1rem;
        border-radius: 10px; margin: 0.5rem 0;
        border-right: 4px solid #3498db;
    }
    .status-done { color: #27ae60; font-weight: bold; }
    .status-progress { color: #f39c12; font-weight: bold; }
    .status-pending { color: #95a5a6; }
    .status-error { color: #e74c3c; font-weight: bold; }
    .output-box {
        background: white; padding: 2rem;
        border-radius: 10px; border: 1px solid #e0e0e0;
        min-height: 400px; max-height: 600px;
        overflow-y: auto;
        font-family: 'B Nazanin', 'Tahoma', sans-serif;
        font-size: 14px; line-height: 2;
    }
    .progress-text {
        font-size: 1.3rem; font-weight: bold;
        text-align: center; color: #27ae60; margin: 1rem 0;
    }
    .pause-notice {
        background: #fff3cd; border: 2px solid #ffc107;
        padding: 1.5rem; border-radius: 10px;
        text-align: center; margin: 1rem 0;
        color: #856404; font-weight: bold;
    }
    .limit-warning {
        background: #fff3cd; border: 2px solid #ffc107;
        padding: 1.5rem; border-radius: 10px;
        text-align: center; margin: 1rem 0;
    }
    .limit-error {
        background: #f8d7da; border: 2px solid #f5c6cb;
        padding: 1.5rem; border-radius: 10px;
        text-align: center; margin: 1rem 0;
    }
    .limit-success {
        background: #d4edda; border: 2px solid #28a745;
        padding: 1.5rem; border-radius: 10px;
        text-align: center; margin: 1rem 0;
        color: #155724;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# توابع کمکی
# ==========================================

def read_file_content(uploaded_file):
    """خواندن محتوای فایل آپلود شده"""
    try:
        if uploaded_file.name.lower().endswith('.docx'):
            from docx import Document
            import io
            doc = Document(io.BytesIO(uploaded_file.read()))
            return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
        else:
            return uploaded_file.getvalue().decode('utf-8', errors='ignore')
    except Exception as e:
        raise Exception(f"خطا در خواندن فایل: {e}")


def check_section_limit():
    """
    ✅ بررسی محدودیت بخش‌ها (نه درخواست‌ها)
    بازگرداندن وضعیت محدودیت بخش
    """
    today = date.today()
    
    # اگر تاریخ روز تغییر کرده، شمارنده را ریست کن
    if st.session_state.get('last_usage_date') != today:
        st.session_state.sections_generated_today = 0
        st.session_state.last_usage_date = today
    
    current_count = st.session_state.get('sections_generated_today', 0)
    remaining = SECTIONS_PER_SESSION - current_count
    
    return {
        'exceeded': current_count >= SECTIONS_PER_SESSION,
        'count': current_count,
        'remaining': max(0, remaining),
        'limit': SECTIONS_PER_SESSION
    }


def increment_section_count():
    """
    ✅ افزایش شمارنده بخش‌های تولید شده
    (بعد از تولید هر بخش فراخوانی می‌شود)
    """
    today = date.today()
    
    if st.session_state.get('last_usage_date') != today:
        st.session_state.sections_generated_today = 0
        st.session_state.last_usage_date = today
    
    st.session_state.sections_generated_today = st.session_state.get('sections_generated_today', 0) + 1


def get_api_key():
    """دریافت API key مناسب"""
    if st.session_state.get('user_api_key'):
        return st.session_state.user_api_key, 'personal'
    
    try:
        default_key = st.secrets.get("GROQ_API_KEY")
        if default_key:
            return default_key, 'default'
    except:
        pass
    
    return None, 'none'

# ==========================================
# Session State
# ==========================================

# Generator
if 'generator' not in st.session_state:
    st.session_state.generator = AIGenerator()

# Sections
if 'sections' not in st.session_state:
    st.session_state.sections = []

if 'current_index' not in st.session_state:
    st.session_state.current_index = 0

if 'previous_text' not in st.session_state:
    st.session_state.previous_text = ""

if 'is_running' not in st.session_state:
    st.session_state.is_running = False

if 'output_content' not in st.session_state:
    st.session_state.output_content = []

if 'document' not in st.session_state:
    st.session_state.document = None

# Info
if 'topic' not in st.session_state:
    st.session_state.topic = ""

if 'doc_type' not in st.session_state:
    st.session_state.doc_type = "پروپوزال"

if 'model_name' not in st.session_state:
    st.session_state.model_name = None

# API
if 'sections_generated_today' not in st.session_state:
    st.session_state.sections_generated_today = 0

if 'last_usage_date' not in st.session_state:
    st.session_state.last_usage_date = date.today()

if 'user_api_key' not in st.session_state:
    st.session_state.user_api_key = None

if 'api_mode' not in st.session_state:
    st.session_state.api_mode = "استفاده از API پیش‌فرض (رایگان)"

# Dialogs state
if 'show_structure_dialog' not in st.session_state:
    st.session_state.show_structure_dialog = False

if 'show_references_dialog' not in st.session_state:
    st.session_state.show_references_dialog = False

if 'show_ref_sections_dialog' not in st.session_state:
    st.session_state.show_ref_sections_dialog = False

if 'show_pause_dialog' not in st.session_state:
    st.session_state.show_pause_dialog = False

# Structure
if 'custom_structure_text' not in st.session_state:
    st.session_state.custom_structure_text = ""

# References
if 'references_text' not in st.session_state:
    st.session_state.references_text = ""

# Pause
if 'pause_active' not in st.session_state:
    st.session_state.pause_active = False

if 'pause_end_time' not in st.session_state:
    st.session_state.pause_end_time = None

# ✅ جدید: شمارنده بخش‌های تولید شده در این session
if 'sections_in_current_session' not in st.session_state:
    st.session_state.sections_in_current_session = 0

# ==========================================
# هدر اصلی
# ==========================================

st.markdown('<div class="main-header">📝 پایاپرو</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">سامانه هوشمند تولید خودکار متون آکادمیک</div>', unsafe_allow_html=True)
st.divider()

# ==========================================
# Sidebar
# ==========================================

with st.sidebar:
    st.header("⚙️ تنظیمات")
    
    # ==========================================
    # 🔑 تنظیمات API
    # ==========================================
    st.subheader("🔑 تنظیمات API")
    
    api_mode = st.radio(
        "روش استفاده از API",
        ["استفاده از API پیش‌فرض (رایگان)", "استفاده از API Key شخصی"],
        index=0 if st.session_state.api_mode == "استفاده از API پیش‌فرض (رایگان)" else 1
    )
    st.session_state.api_mode = api_mode
    
    if api_mode == "استفاده از API Key شخصی":
        user_api_key = st.text_input(
            "API Key خود را وارد کنید",
            value=st.session_state.user_api_key or "",
            type="password",
            placeholder="gsk_xxxxxxxxxxxxxxxx"
        )
        
        if user_api_key:
            if len(user_api_key) < 20:
                st.error("❌ API Key نامعتبر است")
                st.session_state.user_api_key = None
            else:
                st.session_state.user_api_key = user_api_key
                st.success("✅ API Key وارد شد")
                st.info(" **محدودیت: نامحدود**")
        else:
            st.session_state.user_api_key = None
            st.warning("⚠️ لطفاً API Key خود را وارد کنید")
        
        with st.expander("📖 راهنمای دریافت API Key رایگان"):
            st.markdown("""
            **مراحل دریافت API Key رایگان از Groq:**
            
            1️⃣ به سایت [console.groq.com](https://console.groq.com) بروید
            
            2️ با ایمیل ثبت‌نام کنید (رایگان)
            
            3️⃣ روی **API Keys** کلیک کنید
            
            4️⃣ روی **Create API Key** کلیک کنید
            
            5️⃣ کلید را کپی کنید و در کادر بالا وارد کنید
            
            ---
            
            ️ **زمان:** ۲ دقیقه | 💰 **هزینه:** رایگان
            """)
    else:
        # ✅ نمایش محدودیت بخش (نه درخواست)
        limit_info = check_section_limit()
        if limit_info['exceeded']:
            st.error(f"⛔ محدودیت {SECTIONS_PER_SESSION} بخش در این نوبت تمام شد")
            st.info("💡 برای ادامه، دوباره روی «شروع نگارش» کلیک کنید")
        else:
            st.warning(f"⚠️ {limit_info['remaining']} بخش باقی‌مانده از {limit_info['limit']} بخش")
        st.info(f"📊 تولید شده در این نوبت: {limit_info['count']} از {limit_info['limit']}")
    
    st.divider()
    
    # ==========================================
    # 🤖 مدل هوش مصنوعی
    # ==========================================
    st.subheader("🤖 مدل هوش مصنوعی")
    from config import MODELS
    
    if st.session_state.model_name is None:
        st.session_state.model_name = list(MODELS.values())[0]
    
    model_name = st.selectbox(
        "انتخاب مدل",
        list(MODELS.values()),
        index=list(MODELS.values()).index(st.session_state.model_name) if st.session_state.model_name in MODELS.values() else 0
    )
    st.session_state.model_name = model_name
    
    st.divider()
    
    # ==========================================
    # 📋 اطلاعات سند
    # ==========================================
    st.subheader("📋 اطلاعات سند")
    
    topic = st.text_input(
        "موضوع پژوهش",
        value=st.session_state.topic,
        placeholder="مثال: بررسی شرط تنصیف در حقوق ایران"
    )
    st.session_state.topic = topic
    
    doc_type = st.selectbox(
        "نوع سند",
        list(OUTLINES.keys()),
        index=list(OUTLINES.keys()).index(st.session_state.doc_type) if st.session_state.doc_type in OUTLINES else 1
    )
    st.session_state.doc_type = doc_type
    
    st.divider()
    
    # ==========================================
    # 🏗️ حالت ساختار
    # ==========================================
    st.subheader("🏗️ حالت ساختار")
    
    structure_mode = st.radio(
        "حالت ساختار",
        ["خودکار", "سفارشی"],
        index=0 if get_structure_mode() == "auto" else 1
    )
    
    if structure_mode == "خودکار":
        set_structure_mode("auto")
        st.session_state.sections = OUTLINES.get(st.session_state.doc_type, [])
    else:
        set_structure_mode("custom")
        if st.button("✎ ویرایش ساختار", use_container_width=True):
            st.session_state.show_structure_dialog = True
            st.rerun()
    
    st.divider()
    
    # ==========================================
    # 📚 حالت منابع
    # ==========================================
    st.subheader("📚 حالت منابع")
    
    ref_mode = st.radio(
        "حالت منابع",
        ["خودکار", "سفارشی"],
        index=0 if get_reference_mode() == "auto" else 1
    )
    
    if ref_mode == "خودکار":
        set_reference_mode("auto")
    else:
        set_reference_mode("custom")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📚 بارگذاری منابع", use_container_width=True):
                st.session_state.show_references_dialog = True
                st.rerun()
        with col2:
            if st.button("🎯 انتخاب بخش‌ها", use_container_width=True):
                st.session_state.show_ref_sections_dialog = True
                st.rerun()
        
        if has_user_references():
            st.success(f"✅ {get_user_references_count()} منبع بارگذاری شده")
    
    st.divider()
    
    # ==========================================
    # ⏸ تنظیمات توقف
    # ==========================================
    st.subheader("⏸ تنظیمات توقف")
    
    if st.button(" تنظیمات توقف", use_container_width=True):
        st.session_state.show_pause_dialog = True
        st.rerun()
    
    pause_settings = get_pause_settings()
    if pause_settings['enabled']:
        st.info(f"✅ توقف فعال: هر {pause_settings['every_n']} بخش، {pause_settings['duration_minutes']} دقیقه")
    else:
        st.info("ℹ️ توقف غیرفعال")
    
    st.divider()
    
    # ==========================================
    # 📊 وضعیت
    # ==========================================
    st.subheader("📊 وضعیت")
    
    if st.session_state.sections:
        st.info(f" تعداد بخش‌ها: {len(st.session_state.sections)}")
        st.info(f"✅ تکمیل شده: {st.session_state.current_index}")
    else:
        st.warning("هنوز بخشی تعریف نشده")
    
    st.divider()
    
    # دکمه ریست
    if st.button("🔄 ریست کردن", use_container_width=True):
        st.session_state.sections = []
        st.session_state.current_index = 0
        st.session_state.previous_text = ""
        st.session_state.output_content = []
        st.session_state.document = None
        st.session_state.is_running = False
        st.session_state.pause_active = False
        st.session_state.sections_in_current_session = 0
        st.rerun()

# ==========================================
# Dialog: ویرایش ساختار
# ==========================================

if st.session_state.show_structure_dialog:
    with st.sidebar.expander("✎ ویرایش ساختار دلخواه", expanded=True):
        st.markdown("**ساختار سند خود را وارد کنید (هر خط یک بخش)**")
        
        if not st.session_state.custom_structure_text:
            current = get_custom_structure_with_numbers()
            if current:
                lines = []
                for item in current:
                    if item.get("number"):
                        lines.append(f"{item['number']}- {item['title']}")
                    else:
                        lines.append(item["title"])
                st.session_state.custom_structure_text = "\n".join(lines)
            else:
                st.session_state.custom_structure_text = (
                    "1- مقدمه\n"
                    "2- فصل اول: کلیات تحقیق\n"
                    "3- فصل دوم: مبانی نظری\n"
                    "4- فصل سوم: روش تحقیق\n"
                    "5- فصل چهارم: یافته‌ها\n"
                    "6- فصل پنجم: نتیجه‌گیری\n"
                    "7- منابع"
                )
        
        structure_text = st.text_area(
            "ساختار:",
            value=st.session_state.custom_structure_text,
            height=250,
            key="structure_text_input"
        )
        st.session_state.custom_structure_text = structure_text
        
        structure = parse_custom_structure_with_numbers(structure_text)
        numbered_count = sum(1 for item in structure if item.get("number"))
        st.info(f"📊 {len(structure)} بخش | {numbered_count} بخش شماره‌دار")
        
        uploaded_file = st.file_uploader(
            "📂 بارگذاری از فایل",
            type=['txt', 'docx'],
            key="structure_file"
        )
        
        if uploaded_file:
            try:
                content = read_file_content(uploaded_file)
                st.session_state.custom_structure_text = content
                st.success(f"✓ فایل بارگذاری شد: {uploaded_file.name}")
                st.rerun()
            except Exception as e:
                st.error(f"❌ خطا: {e}")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("👁 پیش‌نمایش"):
                if structure:
                    preview_text = "\n".join([
                        f"{item.get('number', '')}- {item['title']}" if item.get('number') else f"  {item['title']}"
                        for item in structure
                    ])
                    st.info(f"**پیش‌نمایش ({len(structure)} بخش):**\n\n{preview_text}")
                else:
                    st.warning("هیچ بخشی شناسایی نشد")
        
        with col2:
            if st.button("✓ تأیید و اعمال", type="primary"):
                if structure:
                    set_custom_structure(structure)
                    st.session_state.sections = get_custom_structure()
                    st.success(f"✓ {len(structure)} بخش اعمال شد")
                    st.session_state.show_structure_dialog = False
                    st.rerun()
                else:
                    st.error("لطفاً حداقل یک بخش وارد کنید")
        
        with col3:
            if st.button("✗ لغو"):
                st.session_state.show_structure_dialog = False
                st.rerun()

# ==========================================
# Dialog: بارگذاری منابع
# ==========================================

if st.session_state.show_references_dialog:
    with st.sidebar.expander("📚 بارگذاری منابع", expanded=True):
        st.markdown("**منابع خود را وارد کنید (فارسی و انگلیسی)**")
        
        refs_text = st.text_area(
            "منابع:",
            value=st.session_state.references_text,
            height=200,
            key="refs_text_input"
        )
        st.session_state.references_text = refs_text
        
        parsed = parse_user_references(refs_text)
        pc = len(parsed["persian"])
        ec = len(parsed["english"])
        st.info(f"📊 {pc} فارسی | {ec} انگلیسی")
        
        uploaded_file = st.file_uploader(
            "📂 بارگذاری از فایل",
            type=['txt', 'docx'],
            key="refs_file"
        )
        
        if uploaded_file:
            try:
                content = read_file_content(uploaded_file)
                st.session_state.references_text = content
                st.success(f"✓ فایل بارگذاری شد: {uploaded_file.name}")
                st.rerun()
            except Exception as e:
                st.error(f"❌ خطا: {e}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("✓ تأیید و بارگذاری", type="primary"):
                if refs_text.strip():
                    set_user_references(refs_text)
                    count = get_user_references_count()
                    st.success(f"✓ {count} منبع بارگذاری شد")
                    st.session_state.show_references_dialog = False
                    st.rerun()
                else:
                    st.error("لطفاً حداقل یک منبع وارد کنید")
        
        with col2:
            if st.button("✗ لغو"):
                st.session_state.show_references_dialog = False
                st.rerun()

# ==========================================
# Dialog: انتخاب بخش‌های رفرنس‌دار
# ==========================================

if st.session_state.show_ref_sections_dialog:
    with st.sidebar.expander("🎯 انتخاب بخش‌های رفرنس‌دار", expanded=True):
        if not has_user_references():
            st.warning("⚠️ ابتدا منابع را بارگذاری کنید")
        else:
            st.info(f"📚 {get_user_references_count()} منبع بارگذاری شده")
            
            current_mode = get_sections_for_user_references()
            
            mode_option = st.radio(
                "حالت کلی:",
                ["همه بخش‌های دارای رفرنس", "هیچ‌کدام", "انتخاب دستی"],
                index=0 if current_mode == "all" else (1 if current_mode == "none" else 2)
            )
            
            if mode_option == "انتخاب دستی":
                all_sections = st.session_state.sections or OUTLINES.get(st.session_state.doc_type, [])
                
                selected_sections = []
                for section in all_sections:
                    default_checked = (
                        (isinstance(current_mode, list) and section in current_mode) or
                        (section in SECTIONS_WITH_REFERENCES)
                    )
                    if st.checkbox(section, value=default_checked, key=f"ref_{section}"):
                        selected_sections.append(section)
                
                if st.button("✓ اعمال انتخاب", type="primary"):
                    if selected_sections:
                        set_sections_for_user_references(selected_sections)
                        st.success(f"✓ {len(selected_sections)} بخش انتخاب شد")
                        st.session_state.show_ref_sections_dialog = False
                        st.rerun()
                    else:
                        st.error("حداقل یک بخش انتخاب کنید")
            else:
                if st.button("✓ اعمال", type="primary"):
                    if mode_option == "همه بخش‌های دارای رفرنس":
                        set_sections_for_user_references("all")
                    else:
                        set_sections_for_user_references("none")
                    st.success("✓ اعمال شد")
                    st.session_state.show_ref_sections_dialog = False
                    st.rerun()
            
            if st.button("✗ لغو"):
                st.session_state.show_ref_sections_dialog = False
                st.rerun()

# ==========================================
# Dialog: تنظیمات توقف
# ==========================================

if st.session_state.show_pause_dialog:
    with st.sidebar.expander("⏸ تنظیمات توقف", expanded=True):
        st.markdown("**تنظیمات توقف برای جلوگیری از محدودیت Billing**")
        
        settings = get_pause_settings()
        
        enabled = st.checkbox(
            "✓ فعال‌سازی توقف خودکار",
            value=settings['enabled']
        )
        
        every_n = st.number_input(
            "توقف بعد از هر (بخش)",
            min_value=1, max_value=20,
            value=settings['every_n'],
            step=1
        )
        
        duration = st.number_input(
            "مدت توقف (دقیقه)",
            min_value=1, max_value=30,
            value=settings['duration_minutes'],
            step=1
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("✓ ذخیره", type="primary"):
                set_pause_settings(enabled, every_n, duration)
                status = "فعال" if enabled else "غیرفعال"
                st.success(f"✓ ذخیره شد ({status})")
                st.session_state.show_pause_dialog = False
                st.rerun()
        
        with col2:
            if st.button(" لغو"):
                st.session_state.show_pause_dialog = False
                st.rerun()

# ==========================================
# تنظیم بخش‌ها
# ==========================================

if not st.session_state.sections and st.session_state.doc_type:
    if get_structure_mode() == "auto":
        st.session_state.sections = OUTLINES.get(st.session_state.doc_type, [])

# ==========================================
# محتوای اصلی
# ==========================================

col1, col2 = st.columns([1, 2])

# ==========================================
# ستون چپ: لیست بخش‌ها
# ==========================================

with col1:
    st.markdown('<div class="section-title">📋 بخش‌های سند</div>', unsafe_allow_html=True)
    
    if st.session_state.sections:
        for i, section in enumerate(st.session_state.sections):
            if i < st.session_state.current_index:
                status_icon, status_class, status_text = "✅", "status-done", "تکمیل شده"
            elif i == st.session_state.current_index and st.session_state.is_running:
                status_icon, status_class, status_text = "⏳", "status-progress", "در حال نگارش..."
            elif st.session_state.is_running and i > st.session_state.current_index:
                status_icon, status_class, status_text = "⏸️", "status-pending", "در انتظار"
            else:
                status_icon, status_class, status_text = "⏸️", "status-pending", "در انتظار"
            
            section_number = None
            if get_structure_mode() == "custom":
                for item in get_custom_structure_with_numbers():
                    if item["title"] == section:
                        section_number = item.get("number")
                        break
            
            display_text = f"{section_number}- {section}" if section_number else f"{i+1}. {section}"
            
            st.markdown(
                f'<div class="section-box">'
                f'<span class="{status_class}">{status_icon} {status_text}</span><br>'
                f'<strong>{display_text}</strong>'
                f'</div>',
                unsafe_allow_html=True
            )
    else:
        st.info("هنوز بخشی تعریف نشده است")

# ==========================================
# ستون راست: خروجی و کنترل‌ها
# ==========================================

with col2:
    st.markdown('<div class="section-title">📝 متن تولیدی</div>', unsafe_allow_html=True)
    
    # ✅ بررسی محدودیت بخش (نه درخواست)
    limit_info = check_section_limit()
    api_key, api_type = get_api_key()
    
    can_start = True
    limit_message = ""
    limit_type = "error"  # error یا warning
    
    if api_type == 'default' and limit_info['exceeded']:
        can_start = False
        limit_message = f"⛔ محدودیت {SECTIONS_PER_SESSION} بخش در این نوبت تمام شد"
        limit_type = "error"
    elif api_type == 'none':
        can_start = False
        limit_message = "❌ API Key در دسترس نیست"
        limit_type = "error"
    elif api_type == 'default' and not limit_info['exceeded']:
        limit_message = f"️ {limit_info['remaining']} بخش باقی‌مانده از {SECTIONS_PER_SESSION} بخش در این نوبت"
        limit_type = "warning"
    
    # دکمه‌های کنترل
    btn_col1, btn_col2, btn_col3 = st.columns(3)
    
    with btn_col1:
        start_clicked = st.button(
            "▶ شروع نگارش",
            type="primary",
            use_container_width=True,
            disabled=st.session_state.is_running or not st.session_state.topic or not can_start
        )
    
    with btn_col2:
        stop_clicked = st.button(
            "⛔ توقف",
            use_container_width=True,
            disabled=not st.session_state.is_running
        )
    
    with btn_col3:
        generation_complete = (
            st.session_state.document is not None
            and not st.session_state.is_running
            and st.session_state.current_index > 0
            and st.session_state.current_index >= len(st.session_state.sections)
        )
        st.button(
            "⬇ دانلود Word",
            use_container_width=True,
            disabled=not generation_complete
        )
    
    # ✅ نمایش پیام محدودیت
    if limit_message:
        if limit_type == "error":
            st.markdown(
                f'<div class="limit-error">'
                f'<h3 style="color:#721c24;">{limit_message}</h3>'
                f'<p>لطفاً از API Key شخصی استفاده کنید یا دوباره تلاش کنید.</p>'
                f'</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f'<div class="limit-warning">'
                f'<strong>{limit_message}</strong><br>'
                f'<small>پس از تولید {SECTIONS_PER_SESSION} بخش، نگارش متوقف می‌شود. برای ادامه، دوباره کلیک کنید.</small>'
                f'</div>',
                unsafe_allow_html=True
            )
    
    st.divider()
    
    # نوار پیشرفت
    if st.session_state.sections:
        total = len(st.session_state.sections)
        progress = st.session_state.current_index / total if total > 0 else 0
        
        st.progress(progress)
        
        if st.session_state.pause_active and st.session_state.pause_end_time:
            remaining = st.session_state.pause_end_time - time.time()
            if remaining > 0:
                minutes = int(remaining // 60)
                seconds = int(remaining % 60)
                st.markdown(
                    f'<div class="pause-notice">'
                    f'⏸ توقف خودکار: {minutes:02d}:{seconds:02d} باقی‌مانده'
                    f'</div>',
                    unsafe_allow_html=True
                )
            else:
                st.session_state.pause_active = False
                st.session_state.pause_end_time = None
                st.rerun()
        else:
            st.markdown(
                f'<div class="progress-text">'
                f'{int(progress * 100)}٪ | بخش {st.session_state.current_index} از {total}'
                f'</div>',
                unsafe_allow_html=True
            )
    
    st.divider()
    
    # نمایش خروجی
    st.markdown('<div class="section-title">📄 محتوای تولید شده</div>', unsafe_allow_html=True)
    
    output_html = '<div class="output-box">'
    
    if not st.session_state.output_content:
        output_html += '<p style="color: #95a5a6; text-align: center; padding: 2rem;">هنوز متنی تولید نشده است...</p>'
    else:
        for item in st.session_state.output_content:
            if item['type'] == 'title':
                output_html += f'<div class="section-title">{item["content"]}</div>'
            elif item['type'] == 'content':
                output_html += f'<div style="margin: 1rem 0;">{item["content"]}</div>'
            elif item['type'] == 'pause':
                output_html += f'<div class="pause-notice">{item["content"]}</div>'
            elif item['type'] == 'limit_stop':
                output_html += f'<div class="limit-success">{item["content"]}</div>'
    
    output_html += '</div>'
    st.markdown(output_html, unsafe_allow_html=True)

# ==========================================
# ✅ منطق شروع تولید (با محدودیت ۳ بخش)
# ==========================================

if start_clicked:
    limit_info = check_section_limit()
    api_key, api_type = get_api_key()
    
    if api_type == 'default' and limit_info['exceeded']:
        st.error(f"⛔ محدودیت {SECTIONS_PER_SESSION} بخش در این نوبت تمام شد. دوباره کلیک کنید تا ۳ بخش بعدی تولید شود.")
    elif api_key is None:
        st.error("❌ API Key در دسترس نیست")
    else:
        # ✅ ریست شمارنده بخش‌های این session (نه روزانه)
        st.session_state.sections_in_current_session = 0
        
        st.session_state.is_running = True
        st.session_state.previous_text = ""
        st.session_state.output_content = []
        st.session_state.pause_active = False
        
        # ✅ current_index را ریست نمی‌کنیم تا ادامه از بخش قبلی باشد
        # اگر اولین بار است، از 0 شروع می‌شود
        if st.session_state.current_index == 0:
            st.session_state.output_content = []
        
        try:
            if st.session_state.document is None or st.session_state.current_index == 0:
                st.session_state.document = DocumentManager(
                    st.session_state.topic, st.session_state.doc_type
                )
            
            if api_type == 'personal':
                st.success("✓ شروع نگارش با API Key شخصی (نامحدود)")
            else:
                remaining = SECTIONS_PER_SESSION - st.session_state.sections_in_current_session
                st.success(f"✓ شروع نگارش ({remaining} بخش باقی‌مانده در این نوبت)")
            
            st.rerun()
        except Exception as e:
            st.error(f"❌ خطا: {e}")
            st.session_state.is_running = False

# ==========================================
# منطق توقف
# ==========================================

if stop_clicked:
    st.session_state.is_running = False
    st.session_state.pause_active = False
    st.session_state.generator.stop()
    st.warning("⛔ نگارش متوقف شد")
    st.rerun()

# ==========================================
# ✅ حلقه تولید بخش‌ها (با محدودیت ۳ بخش)
# ==========================================

if st.session_state.is_running and st.session_state.sections:
    current_idx = st.session_state.current_index
    total_sections = len(st.session_state.sections)
    
    # ✅ بررسی محدودیت ۳ بخش
    limit_info = check_section_limit()
    api_key, api_type = get_api_key()
    
    if api_type == 'default' and limit_info['exceeded']:
        # محدودیت رسید - توقف نگارش
        st.session_state.is_running = False
        st.session_state.sections_in_current_session = 0  # ریست برای نوبت بعدی
        
        st.session_state.output_content.append({
            'type': 'limit_stop',
            'content': f"⏸ نگارش موقتاً متوقف شد (محدودیت {SECTIONS_PER_SESSION} بخش در این نوبت).<br>برای تولید ۳ بخش بعدی، دوباره روی «شروع نگارش» کلیک کنید."
        })
        
        st.info(f"⏸ {SECTIONS_PER_SESSION} بخش در این نوبت تولید شد. برای ادامه، دوباره کلیک کنید.")
        st.rerun()
    
    # بررسی Pause
    if should_pause_at_section(current_idx) and current_idx > 0:
        if not st.session_state.pause_active:
            pause_settings = get_pause_settings()
            st.session_state.pause_active = True
            st.session_state.pause_end_time = time.time() + (pause_settings['duration_minutes'] * 60)
            
            st.session_state.output_content.append({
                'type': 'pause',
                'content': f"⏸ توقف خودکار به مدت {pause_settings['duration_minutes']} دقیقه"
            })
            
            st.rerun()
        else:
            remaining = st.session_state.pause_end_time - time.time()
            if remaining > 0:
                st.info(f"⏸ در حال توقف... {int(remaining)} ثانیه باقی‌مانده")
                time.sleep(1)
                st.rerun()
            else:
                st.session_state.pause_active = False
                st.session_state.pause_end_time = None
                st.session_state.output_content.append({
                    'type': 'pause',
                    'content': "▶ ادامه نگارش..."
                })
                st.rerun()
    
    # تولید بخش
    if current_idx < total_sections:
        section = st.session_state.sections[current_idx]
        
        st.info(f"⏳ در حال نگارش بخش {current_idx + 1} از {total_sections}: {section}")
        
        try:
            section_number = None
            if get_structure_mode() == "custom":
                for item in get_custom_structure_with_numbers():
                    if item["title"] == section:
                        section_number = item.get("number")
                        break
            
            display_title = f"{section_number}- {section}" if section_number else section
            
            st.session_state.output_content.append({
                'type': 'title',
                'content': display_title
            })
            
            api_key, api_type = get_api_key()
            
            if is_long_section(section):
                parts_prompts = generate_long_section_in_parts(
                    st.session_state.topic, st.session_state.doc_type,
                    section, st.session_state.previous_text
                )
                full_result = ""
                
                for part_prompt in parts_prompts:
                    if not st.session_state.is_running:
                        break
                    
                    part_result = st.session_state.generator.generate(
                        model=st.session_state.model_name,
                        prompt=part_prompt,
                        callback=lambda t: None,
                        api_key=api_key
                    )
                    
                    if part_result:
                        full_result += part_result
                
                result = full_result
            else:
                prompt = build_prompt(
                    st.session_state.topic, st.session_state.doc_type,
                    section, st.session_state.previous_text
                )
                
                result = st.session_state.generator.generate(
                    model=st.session_state.model_name,
                    prompt=prompt,
                    callback=lambda t: None,
                    api_key=api_key
                )
            
            if result and len(result.strip()) > 0:
                st.session_state.output_content.append({
                    'type': 'content',
                    'content': result
                })
                
                st.session_state.previous_text += result + "\n\n"
                
                if st.session_state.document:
                    st.session_state.document.add_section(section, result)
                    st.session_state.document.save_all()
                
                # ✅ افزایش شمارنده بخش‌های تولید شده
                increment_section_count()
                st.session_state.sections_in_current_session += 1
                
                st.session_state.current_index += 1
                st.rerun()
            else:
                st.error(f"❌ خطا در تولید بخش: {section}")
                st.session_state.current_index += 1
                st.rerun()
        
        except Exception as e:
            st.error(f"❌ خطا در بخش {section}: {str(e)}")
            st.session_state.current_index += 1
            st.rerun()
    
    else:
        # اتمام کل سند
        st.session_state.is_running = False
        st.session_state.sections_in_current_session = 0
        st.success("🎉 نگارش کل سند با موفقیت تکمیل شد!")
        st.balloons()

# ==========================================
# دکمه دانلود و آمار نهایی
# ==========================================

generation_complete = (
    st.session_state.document is not None
    and not st.session_state.is_running
    and st.session_state.current_index > 0
    and st.session_state.current_index >= len(st.session_state.sections)
)

if generation_complete:
    st.divider()
    st.success("🎉 نگارش کل سند تکمیل شد! فایل Word آماده دانلود است.")
    
    st.subheader("📊 آمار نهایی")
    
    col_s1, col_s2, col_s3 = st.columns(3)
    
    with col_s1:
        st.metric(" تعداد بخش‌ها", len(st.session_state.sections))
    
    with col_s2:
        st.metric("✅ تکمیل شده", st.session_state.current_index)
    
    with col_s3:
        total_words = sum(
            len(item.get("content", "").split())
            for item in st.session_state.output_content
            if item.get("type") == "content"
        )
        st.metric(" کلمات تقریبی", f"{total_words:,}")
    
    st.divider()
    
    try:
        st.session_state.document.save_all()
        
        docx_path = st.session_state.document.docx_path
        
        with open(docx_path, "rb") as f:
            file_bytes = f.read()
        
        safe_topic = "".join(
            c for c in st.session_state.topic if c.isalnum() or c in " _-"
        )[:40]
        file_name = (
            f"{st.session_state.doc_type}_{safe_topic}"
            f"_{datetime.now().strftime('%Y%m%d_%H%M')}.docx"
        )
        
        st.download_button(
            label="⬇ دانلود فایل Word",
            data=file_bytes,
            file_name=file_name,
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True,
            type="primary",
        )
        
        st.info(f"📁 نام فایل: {file_name}")
    
    except Exception as e:
        st.error(f"❌ خطا: {e}")

# ==========================================
# پیام وضعیت کلی
# ==========================================

if not st.session_state.is_running and not generation_complete and not st.session_state.pause_active:
    limit_info = check_section_limit()
    api_key, api_type = get_api_key()
    
    if api_type == 'default' and limit_info['exceeded'] and st.session_state.current_index > 0:
        # ✅ محدودیت ۳ بخش رسیده - پیام ادامه
        remaining_sections = len(st.session_state.sections) - st.session_state.current_index
        st.markdown(
            f'<div class="limit-success">'
            f'<h3 style="color:#155724;">⏸ {SECTIONS_PER_SESSION} بخش در این نوبت تولید شد</h3>'
            f'<p>برای تولید {remaining_sections} بخش باقی‌مانده، دوباره روی «شروع نگارش» کلیک کنید.</p>'
            f'</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div style="text-align:center;padding:2rem;'
            'background:#e8f5e9;border-radius:10px;margin:1rem 0;">'
            '<h3 style="color:#27ae60;">✅ آماده شروع نگارش</h3>'
            '<p>روی دکمه «شروع نگارش» کلیک کنید.</p>'
            "</div>",
            unsafe_allow_html=True,
        )

elif st.session_state.is_running and not st.session_state.pause_active:
    st.markdown(
        '<div style="text-align:center;padding:2rem;'
        'background:#fff3cd;border-radius:10px;margin:1rem 0;">'
        '<h3 style="color:#f39c12;">⏳ در حال نگارش...</h3>'
        '<p>لطفاً صبر کنید.</p>'
        "</div>",
        unsafe_allow_html=True,
    )

elif generation_complete:
    st.markdown(
        '<div style="text-align:center;padding:2rem;'
        'background:#d4edda;border-radius:10px;margin:1rem 0;">'
        '<h3 style="color:#27ae60;">🎉 نگارش تکمیل شد!</h3>'
        '<p>فایل Word آماده دانلود است.</p>'
        "</div>",
        unsafe_allow_html=True,
    )

# ==========================================
# Footer
# ==========================================

st.divider()
st.markdown(
    '<div style="text-align: center; color: #95a5a6; font-size: 0.9rem; padding: 1rem;">'
    '© 2026 پایاپرو - سامانه هوشمند تولید متون آکادمیک | Powered by AI'
    '</div>',
    unsafe_allow_html=True
)
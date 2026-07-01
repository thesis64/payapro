# ==========================================
# generator.py - AIGenerator (FINAL VERSION)
# ==========================================

import re
import time

from groq import (
    Groq,
    RateLimitError,
    APIConnectionError,
    APIError
)

from config import API_KEY, TEMPERATURE, MAX_TOKENS


class AIGenerator:
    """
    کلاس تولید متن با استفاده از Groq API
    
    ویژگی‌ها:
    - پشتیبانی از API Key پیش‌فرض و شخصی
    - مدیریت خطا و retry
    - streaming برای نمایش زنده
    - پاکسازی خروجی (حذف تگ‌های think)
    """

    def __init__(self):
        """ایجاد کلاینت پیش‌فرض با API key از config"""
        # کلاینت پیش‌فرض (برای API key عمومی)
        self.default_client = None
        if API_KEY:
            try:
                self.default_client = Groq(api_key=API_KEY)
            except Exception as e:
                print(f"⚠️ خطا در ایجاد کلاینت پیش‌فرض: {e}")
        
        # کلاینت‌های کش شده برای API key کاربران
        self._user_clients = {}
        
        # پرچم توقف
        self.stop_flag = False

    # ---------------------------------
    # ✅ ایجاد کلاینت بر اساس API key
    # ---------------------------------
    
    def _get_client(self, api_key=None):
        """
        دریافت کلاینت Groq بر اساس API key
        
        Args:
            api_key: API key کاربر (اختیاری)
                    اگر None باشد، از کلاینت پیش‌فرض استفاده می‌شود
        
        Returns:
            Groq client object
        
        Raises:
            ValueError: اگر هیچ API key در دسترس نباشد
        """
        # اگر API key کاربر ارائه شده
        if api_key and api_key.strip():
            # کش کردن کلاینت برای جلوگیری از ایجاد مجدد
            if api_key not in self._user_clients:
                try:
                    self._user_clients[api_key] = Groq(api_key=api_key)
                except Exception as e:
                    raise ValueError(f"❌ خطا در ایجاد کلاینت با API key کاربر: {e}")
            
            return self._user_clients[api_key]
        
        # در غیر این صورت، از کلاینت پیش‌فرض استفاده کن
        if self.default_client is None:
            raise ValueError(
                "❌ API key پیش‌فرض در config.py تنظیم نشده است.\n"
                "لطفاً API key خود را در تنظیمات وارد کنید."
            )
        
        return self.default_client

    # ---------------------------------
    # پاک کردن کش کلاینت‌ها
    # ---------------------------------
    
    def clear_client_cache(self):
        """پاک کردن کش کلاینت‌های کاربران (برای آزادسازی حافظه)"""
        self._user_clients.clear()

    # ---------------------------------
    # توقف تولید
    # ---------------------------------

    def stop_generation(self):
        """توقف فرآیند تولید متن"""
        self.stop_flag = True

    def stop(self):
        """متد alias برای stop_generation"""
        self.stop_generation()

    # ---------------------------------
    # پاکسازی خروجی
    # ---------------------------------

    def clean_output(self, text: str) -> str:
        """
        پاکسازی خروجی از تگ‌های think و کاراکترهای اضافی
        
        Args:
            text: متن خام خروجی از مدل
        
        Returns:
            متن پاک‌شده
        """
        if not text:
            return ""

        # حذف تگ‌های <think>...</think>
        text = re.sub(
            r"<think>.*?</think>",
            "",
            text,
            flags=re.DOTALL | re.IGNORECASE
        )

        # حذف تگ‌های <think> باز (بدون بسته شدن)
        text = re.sub(
            r"<think>.*",
            "",
            text,
            flags=re.DOTALL | re.IGNORECASE
        )

        # حذف تگ‌های باقی‌مانده
        text = text.replace("<think>", "")
        text = text.replace("</think>", "")

        # حذف فاصله‌های اضافی در ابتدا و انتها
        text = text.strip()

        return text

    # ---------------------------------
    # ✅ تولید متن (با پشتیبانی از API key کاربر)
    # ---------------------------------

    def generate(
        self,
        model: str,
        prompt: str,
        callback=None,
        api_key: str = None,
        retry: int = 3,
        temperature: float = None,
        max_tokens: int = None
    ) -> str:
        """
        تولید متن با استفاده از Groq API
        
        Args:
            model: نام مدل (مثلاً: llama-3.3-70b-versatile)
            prompt: پرامپت ارسالی به مدل
            callback: تابع callback برای streaming (اختیاری)
            api_key: API key کاربر (اختیاری)
                     اگر None باشد، از API key پیش‌فرض استفاده می‌شود
            retry: تعداد تلاش مجدد در صورت خطا (پیش‌فرض: 3)
            temperature: دمای تولید (اختیاری، پیش‌فرض از config)
            max_tokens: حداکثر توکن (اختیاری، پیش‌فرض از config)
        
        Returns:
            str: متن تولید شده یا پیام خطا
        
        Raises:
            ValueError: اگر API key در دسترس نباشد
        """
        
        # ریست پرچم توقف
        self.stop_flag = False
        
        # استفاده از مقادیر پیش‌فرض در صورت عدم ارائه
        if temperature is None:
            temperature = TEMPERATURE
        if max_tokens is None:
            max_tokens = MAX_TOKENS
        
        # ✅ دریافت کلاینت مناسب بر اساس API key
        try:
            client = self._get_client(api_key)
        except ValueError as e:
            return str(e)
        
        # حلقه تلاش مجدد
        for attempt in range(retry):
            
            result = ""
            
            try:
                # ایجاد درخواست streaming
                stream = client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a professional academic writer. Respond in Persian (Farsi) unless otherwise specified."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    stream=True
                )
                
                # پردازش streaming
                for chunk in stream:
                    
                    # بررسی پرچم توقف
                    if self.stop_flag:
                        return result
                    
                    try:
                        delta = chunk.choices[0].delta.content
                    except (AttributeError, IndexError):
                        continue
                    
                    if not delta:
                        continue
                    
                    result += delta
                    
                    # فراخوانی callback برای streaming
                    if callback:
                        try:
                            callback(delta)
                        except Exception as e:
                            print(f"⚠️ خطا در callback: {e}")
                
                # پاکسازی خروجی
                result = self.clean_output(result)
                
                return result
                
            except RateLimitError as e:
                # خطای محدودیت نرخ
                error_msg = str(e)
                
                if attempt == retry - 1:
                    return f"[RATE_LIMIT]\nمحدودیت نرخ API: {error_msg}\n\nلطفاً چند دقیقه صبر کنید یا از API Key شخصی استفاده کنید."
                
                # صبر قبل از تلاش مجدد
                wait_time = 60 * (attempt + 1)  # افزایش زمان صبر
                print(f"⏳ محدودیت نرخ - تلاش مجدد در {wait_time} ثانیه...")
                time.sleep(wait_time)
                
            except APIConnectionError as e:
                # خطای اتصال
                if attempt == retry - 1:
                    return f"[CONNECTION_ERROR]\nخطا در اتصال به API: {e}\n\nلطفاً اتصال اینترنت خود را بررسی کنید."
                
                time.sleep(10)
                
            except TimeoutError:
                # خطای timeout
                if attempt == retry - 1:
                    return "[TIMEOUT]\nزمان درخواست به پایان رسید.\n\nلطفاً دوباره تلاش کنید."
                
                time.sleep(10)
                
            except APIError as e:
                # خطای API
                error_msg = str(e)
                
                if attempt == retry - 1:
                    return f"[API_ERROR]\nخطای API: {error_msg}"
                
                time.sleep(5)
                
            except Exception as e:
                # خطای ناشناخته
                if attempt == retry - 1:
                    return f"[UNKNOWN_ERROR]\nخطای ناشناخته: {str(e)}"
                
                time.sleep(5)
        
        return ""


# ==========================================
# تست کلاس (برای اجرای مستقل)
# ==========================================

if __name__ == "__main__":
    # تست ساده
    generator = AIGenerator()
    
    # تست با API key پیش‌فرض
    print("🧪 تست با API key پیش‌فرض...")
    result = generator.generate(
        model="llama-3.3-70b-versatile",
        prompt="یک جمله کوتاه درباره هوش مصنوعی بگو."
    )
    print(f"✅ نتیجه: {result[:100]}...")
    
    # تست با API key شخصی (مثال)
    # print("🧪 تست با API key شخصی...")
    # result = generator.generate(
    #     model="llama-3.3-70b-versatile",
    #     prompt="یک جمله کوتاه درباره هوش مصنوعی بگو.",
    #     api_key="gsk_your_personal_key_here"
    # )
    # print(f"✅ نتیجه: {result[:100]}...")
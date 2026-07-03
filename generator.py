# ==========================================
# generator.py - FIXED (Rate Limit Safe)
# ==========================================

import re
import time
import random

from groq import (
    Groq,
    RateLimitError,
    APIConnectionError,
    APIError
)

from config import API_KEY, TEMPERATURE, MAX_TOKENS, RETRY_DELAY_BASE


class AIGenerator:

    def __init__(self):
        self.default_client = Groq(api_key=API_KEY) if API_KEY else None
        self._user_clients = {}
        self.stop_flag = False

    # ----------------------------
    def _get_client(self, api_key=None):

        if api_key and api_key.strip():
            if api_key not in self._user_clients:
                self._user_clients[api_key] = Groq(api_key=api_key)
            return self._user_clients[api_key]

        if not self.default_client:
            raise ValueError("API key تنظیم نشده است")

        return self.default_client

    # ----------------------------
    def clean_output(self, text: str) -> str:
        if not text:
            return ""

        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        text = re.sub(r"<think>.*", "", text, flags=re.DOTALL)
        text = text.replace("<think>", "").replace("</think>", "")

        return text.strip()

    # ----------------------------
    def stop(self):
        self.stop_flag = True

    # ----------------------------
    def _extract_retry_after(self, error_msg: str):
        """
        تلاش برای استخراج زمان retry از پیام خطا
        """
        match = re.search(r"retry.*?(\d+(\.\d+)?)", error_msg.lower())
        if match:
            try:
                return float(match.group(1))
            except:
                pass
        return None

    # ----------------------------
    def generate(
        self,
        model: str,
        prompt: str,
        callback=None,
        api_key: str = None,
        retry: int = 2,
        temperature: float = None,
        max_tokens: int = None
    ):

        self.stop_flag = False

        temperature = temperature or TEMPERATURE
        max_tokens = max_tokens or MAX_TOKENS

        client = self._get_client(api_key)

        for attempt in range(retry + 1):

            if self.stop_flag:
                return ""

            try:
                stream = client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "system",
                            "content": "Answer in Persian professionally."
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

                result = ""

                for chunk in stream:
                    if self.stop_flag:
                        return result

                    delta = None
                    try:
                        delta = chunk.choices[0].delta.content
                    except:
                        continue

                    if delta:
                        result += delta
                        if callback:
                            try:
                                callback(delta)
                            except:
                                pass

                return self.clean_output(result)

            # =========================
            # RATE LIMIT FIX
            # =========================
            except RateLimitError as e:

                msg = str(e)

                # 1. تلاش برای گرفتن زمان واقعی از خطا
                wait_time = self._extract_retry_after(msg)

                # 2. اگر نبود → backoff نمایی
                if wait_time is None:
                    wait_time = min(
                        RETRY_DELAY_BASE * (2 ** attempt)
                        + random.uniform(0, 1),
                        20
                    )

                print(f"⏳ Rate limit → wait {wait_time:.1f}s")

                time.sleep(wait_time)

            except APIConnectionError:
                time.sleep(5)

            except APIError as e:
                if attempt == retry:
                    return f"[API_ERROR] {str(e)}"
                time.sleep(3)

            except Exception as e:
                if attempt == retry:
                    return f"[ERROR] {str(e)}"
                time.sleep(2)

        return ""
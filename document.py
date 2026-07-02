# ================================
# document.py (نسخه Hugging Face)
# ================================

from docx import Document
from docx.shared import Pt
from pathlib import Path
import os
from datetime import datetime
import tempfile

from config import OUTPUT_FOLDER
from logger import info, error


class DocumentManager:

    def __init__(self, topic: str, doc_type: str):

        self.topic = topic
        self.doc_type = doc_type

        self.doc = Document()
        self.txt_content = ""

        self.file_name = self._safe_filename(topic)

        # ✅ استفاده از پوشه موقت برای Hugging Face
        if os.path.exists('/tmp'):
            self.output_dir = Path('/tmp') / "payapro_output"
        else:
            self.output_dir = OUTPUT_FOLDER
        
        self.output_dir.mkdir(exist_ok=True, parents=True)

        self.docx_path = self.output_dir / f"{self.file_name}.docx"
        self.txt_path = self.output_dir / f"{self.file_name}.txt"

        self._init_document()

    # -----------------------------
    # نام فایل امن
    # -----------------------------
    def _safe_filename(self, name: str):
        return "".join(c if c.isalnum() or c in "_-" else "_" for c in name)

    # -----------------------------
    # شروع سند
    # -----------------------------
    def _init_document(self):

        try:
            title = self.doc.add_heading(self.topic, level=0)
            title.alignment = 1

            self.doc.add_paragraph(f"نوع سند: {self.doc_type}")
            self.doc.add_paragraph(f"تاریخ: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

            self.doc.add_paragraph("\n")

            info("Document initialized")

        except Exception as e:
            error(f"Init error: {e}")

    # -----------------------------
    # افزودن بخش جدید
    # -----------------------------
    def add_section(self, title: str, content: str):

        try:
            # Word
            self.doc.add_heading(title, level=1)

            for paragraph in content.split("\n"):
                if paragraph.strip():
                    p = self.doc.add_paragraph(paragraph)
                    p.style.font.size = Pt(12)

            self.doc.add_paragraph("\n")

            # TXT
            self.txt_content += f"\n\n{title}\n{content}\n"

            info(f"Section added: {title}")

        except Exception as e:
            error(f"Add section error: {e}")

    # -----------------------------
    # ذخیره Word
    # -----------------------------
    def save_docx(self):

        try:
            self.doc.save(self.docx_path)
            info(f"DOCX saved: {self.docx_path}")

        except Exception as e:
            error(f"DOCX save error: {e}")

    # -----------------------------
    # ذخیره TXT
    # -----------------------------
    def save_txt(self):

        try:
            with open(self.txt_path, "w", encoding="utf-8") as f:
                f.write(self.txt_content)

            info(f"TXT saved: {self.txt_path}")

        except Exception as e:
            error(f"TXT save error: {e}")

    # -----------------------------
    # ذخیره کامل
    # -----------------------------
    def save_all(self):

        self.save_docx()
        self.save_txt()

    # -----------------------------
    # ادامه دادن سند (اگر قبلاً وجود داشته باشد)
    # -----------------------------
    def load_existing_txt(self):

        if self.txt_path.exists():
            try:
                with open(self.txt_path, "r", encoding="utf-8") as f:
                    self.txt_content = f.read()

                info("Existing TXT loaded")

            except Exception as e:
                error(f"Load error: {e}")

    # -----------------------------
    # خروجی مسیرها
    # -----------------------------
    def get_paths(self):

        return {
            "docx": str(self.docx_path),
            "txt": str(self.txt_path)
        }
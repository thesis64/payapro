# ================================
# autosave.py
# ================================

import threading
import time

from logger import info, error


class AutoSaver:

    def __init__(self, document_manager, interval=10):

        self.document = document_manager
        self.interval = interval

        self.running = False
        self.thread = None

    # -----------------------------
    # شروع ذخیره خودکار
    # -----------------------------
    def start(self):

        if self.running:
            return

        self.running = True

        self.thread = threading.Thread(
            target=self._run,
            daemon=True
        )

        self.thread.start()

        info("AutoSave started")

    # -----------------------------
    # حلقه ذخیره خودکار
    # -----------------------------
    def _run(self):

        while self.running:

            try:
                time.sleep(self.interval)

                self.document.save_docx()
                self.document.save_txt()

                info("AutoSave executed")

            except Exception as e:
                error(f"AutoSave error: {e}")

    # -----------------------------
    # توقف ذخیره خودکار
    # -----------------------------
    def stop(self):

        self.running = False

        info("AutoSave stopped")

    # -----------------------------
    # ذخیره فوری (دستی)
    # -----------------------------
    def save_now(self):

        try:
            self.document.save_all()
            info("Manual save executed")

        except Exception as e:
            error(f"Manual save error: {e}")
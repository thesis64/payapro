# ================================
# logger.py
# ================================

import logging

from pathlib import Path

from config import LOG_FOLDER

logfile = LOG_FOLDER / "writer.log"

logging.basicConfig(

    filename=logfile,

    level=logging.INFO,

    format="%(asctime)s | %(levelname)s | %(message)s",

    encoding="utf-8"

)


def info(text):

    logging.info(text)


def error(text):

    logging.error(text)


def warning(text):

    logging.warning(text)
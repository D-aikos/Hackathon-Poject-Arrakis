import logging

from .config import settings


class RedactingFilter(logging.Filter):
    def filter(self, record):
        if isinstance(record.msg, str) and settings.GEMINI_API_KEY:
            record.msg = record.msg.replace(settings.GEMINI_API_KEY, "***REDACTED***")
        return True

def setup_logging():
    logger = logging.getLogger()
    logger.setLevel(settings.LOG_LEVEL)
    handler = logging.StreamHandler()
    handler.addFilter(RedactingFilter())
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

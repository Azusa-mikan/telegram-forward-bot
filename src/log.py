from .config import config
import logging

cfg = config()
log_level = cfg.log.level.upper()

log_level_dict = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL
}

logging.basicConfig(
    level=log_level_dict[log_level],
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logging.getLogger("TeleBot").setLevel(logging.ERROR)

telegram_log = logging.getLogger("TELEGRAM")
sqlite_log = logging.getLogger("SQL")
config_log = logging.getLogger("CONFIG")

config_log.info(f"Log level: {log_level}")

import sys
import yaml
import logging
from pydantic import BaseModel, Field, ValidationError

default_cfg = {
    "log": {
        "level": "INFO",
    },
    "telegram": {
        "token": "",
        "only_admin_add_forward": False,
        "admins": []
    }
}

class LogConfig(BaseModel):
    level: str = Field(default="INFO", description="Log level")

    class Config:
        extra = "forbid"

class TelegramConfig(BaseModel):
    token: str = Field(default="", description="Telegram bot token")
    only_admin_add_forward: bool = Field(default=False, description="Only allow admin to add forward")
    admins: list[int] = Field(default=[], description="List of admin user IDs")

    class Config:
        extra = "forbid"

class Config(BaseModel):
    log: LogConfig = Field(default_factory=LogConfig, description="Log configuration")
    telegram: TelegramConfig = Field(default_factory=TelegramConfig, description="Telegram bot configuration")

    class Config:
        extra = "forbid"

def config():
    config_file = "config.yaml"
    try:
        with open(config_file, "r") as f:
            cfg = Config.model_validate(yaml.safe_load(f))
        return cfg
    except FileNotFoundError:
        with open(config_file, "w") as f:
            yaml.dump(default_cfg, f)
        logging.getLogger("CONFIG").info(f"Config file {config_file} not found, created default config file.")
        sys.exit(0)
    except yaml.YAMLError as e:
        logging.getLogger("CONFIG").error(f"Config file {config_file} YAML format error: {e}")
        sys.exit(1)
    except ValidationError as e:
        logging.getLogger("CONFIG").error(f"Config file {config_file} validation error: {e}")
        sys.exit(1)
    except Exception as e:
        logging.getLogger("CONFIG").error(f"Unexpected error while loading config file {config_file}: {e}")
        sys.exit(1)
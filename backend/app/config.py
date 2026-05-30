import os
from pathlib import Path

import yaml


BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config.yaml"
PROJECTS_DIR = BASE_DIR / "projects"
CAD_TEMPLATES_DIR = BASE_DIR / "cad_templates"


class Settings:
    def __init__(self):
        self.project_name: str = "cadXsam"
        self.host: str = "0.0.0.0"
        self.port: int = 8000
        self.debug: bool = True
        self.llm_provider: str = "ollama"
        self.ollama_base_url: str = "http://localhost:11434"
        self.ollama_model: str = "codellama"
        self.ollama_timeout: int = 60
        self.ollama_models_dir: str = "D:\\cadXsam\\ollama_models"
        self.cad_timeout: int = 30
        self.cad_workers: int = 1
        self.max_history: int = 50
        self.projects_dir: str = str(PROJECTS_DIR)

        self._load_config()

    def _load_config(self):
        if CONFIG_PATH.exists():
            with open(CONFIG_PATH) as f:
                data = yaml.safe_load(f) or {}
            for key, value in data.items():
                if hasattr(self, key):
                    setattr(self, key, value)

    @property
    def llm_options(self):
        return {
            "ollama": {
                "base_url": self.ollama_base_url,
                "model": self.ollama_model,
                "timeout": self.ollama_timeout,
            },
        }


settings = Settings()

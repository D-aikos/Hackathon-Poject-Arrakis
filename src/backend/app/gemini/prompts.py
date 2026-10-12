import hashlib
import json
import os
from pathlib import Path
from typing import Dict, Any

from src.backend.app.schemas.gemini import GeminiAnalysis

class PromptManager:
    def __init__(self, prompts_dir: str = None):
        if not prompts_dir:
            base_dir = Path(__file__).parent.parent.parent.parent
            prompts_dir = str(base_dir / "prompts")
        self.prompts_dir = Path(prompts_dir)
        
        self.system_path = self.prompts_dir / "investigator_system.md"
        self.task_path = self.prompts_dir / "investigator_task.md"
        
        self.schema = GeminiAnalysis.model_json_schema()

    def get_prompt_version(self) -> str:
        sys_content = self.system_path.read_text(encoding="utf-8") if self.system_path.exists() else ""
        task_content = self.task_path.read_text(encoding="utf-8") if self.task_path.exists() else ""
        schema_content = json.dumps(self.schema, sort_keys=True)
        combined = sys_content + task_content + schema_content
        return hashlib.sha256(combined.encode("utf-8")).hexdigest()[:8]

    def render_system(self) -> str:
        if not self.system_path.exists():
            return "You are a Cyber Fraud Investigation Agent."
        return self.system_path.read_text(encoding="utf-8")

    def render_task(self, placeholders: Dict[str, str]) -> str:
        if not self.task_path.exists():
            return str(placeholders)
            
        content = self.task_path.read_text(encoding="utf-8")
        
        placeholders["OUTPUT_SCHEMA"] = json.dumps(self.schema, indent=2)
        
        for key, value in placeholders.items():
            content = content.replace(f"{{{{{key}}}}}", value)
            
        return content

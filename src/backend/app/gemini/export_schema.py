import json
from pathlib import Path
from src.backend.app.schemas.gemini import GeminiAnalysis

def main():
    base_dir = Path(__file__).parent.parent.parent.parent.parent
    prompts_dir = base_dir / "prompts"
    prompts_dir.mkdir(exist_ok=True)
    
    schema_path = prompts_dir / "investigation_schema.json"
    schema = GeminiAnalysis.model_json_schema()
    
    with open(schema_path, "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2)

if __name__ == "__main__":
    main()

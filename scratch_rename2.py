import os

start_dir = "c:/Users/dhava/gemini-ai-hackathon-The-Exploiters"

replacements = {
    "GeminiAnalysis": "GeminiAnalysis",
    "GeminiAgentPort": "GeminiAgentPort",
    "MockGeminiAgent": "MockGeminiAgent",
    "GeminiInferredRelationship": "GeminiInferredRelationship",
    "GeminiFinding": "GeminiFinding",
    "GeminiTimelineEvent": "GeminiTimelineEvent",
    "GeminiRecommendation": "GeminiRecommendation",
    "GEMINI_MAX_RETRIES": "GEMINI_MAX_RETRIES",
    "GEMINI_MAX_EVIDENCE_RECORDS": "GEMINI_MAX_EVIDENCE_RECORDS",
    "test_gemini": "test_gemini",
    "gemini_mode": "gemini_mode",
    "StubGeminiAgent": "StubGeminiAgent",
    "LiveGeminiAgent": "LiveGeminiAgent"
}

IGNORE_DIRS = {'.git', 'node_modules', '__pycache__', '.data', 'dist', 'build'}

for root, dirs, files in os.walk(start_dir):
    dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
    for name in files:
        if name.endswith('.py') or name.endswith('.ts') or name.endswith('.tsx') or name.endswith('.json') or name.endswith('.yaml'):
            file_path = os.path.join(root, name)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            except UnicodeDecodeError:
                continue
            
            new_content = content
            for k, v in replacements.items():
                new_content = new_content.replace(k, v)
                
            if new_content != content:
                print(f"Modifying {file_path}")
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)

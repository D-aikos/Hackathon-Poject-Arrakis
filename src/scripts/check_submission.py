import os
import sys

def check_submission():
    root_dir = os.path.join(os.path.dirname(__file__), "..", "..")
    
    # 1. Check required files
    required_files = [
        "submission.yaml",
        "README.md",
        "docs/problem-statement.md",
        "docs/solution-overview.md",
        "docs/architecture.md",
        "docs/setup-guide.md",
        "demo/demo-video-link.txt",
        "demo/live-demo-url.txt",
        "presentation/slides.pdf",
    ]
    
    missing = []
    for f in required_files:
        if not os.path.exists(os.path.join(root_dir, f)):
            missing.append(f)
            
    if missing:
        print("ERROR: Missing required files:")
        for m in missing:
            print(f"  - {m}")
        sys.exit(1)
        
    print("SUCCESS: All required submission files are present.")
    
if __name__ == "__main__":
    check_submission()

import json
import sys
import os

# Add the root directory to sys.path so we can import src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.backend.app.main import app

if __name__ == "__main__":
    openapi_schema = app.openapi()
    with open(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../openapi.json')), "w") as f:
        json.dump(openapi_schema, f, indent=2)
    print("Exported openapi.json to the root directory")

import os
import sys
from pathlib import Path

# Direct script execution puts backend/ on the import path instead of src/.
if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.di.container import Container

app = Container().app()

if __name__ == "__main__":
    app.run(port=int(os.getenv("APP_PORT", "5000")), debug=False)

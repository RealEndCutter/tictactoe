from pathlib import Path

from flask import Blueprint, send_from_directory

DIST = Path(__file__).resolve().parents[3] / "frontend" / "dist"


def create_page_blueprint() -> Blueprint:
    bp = Blueprint("page", __name__, static_folder=DIST / "assets", static_url_path="/assets")

    @bp.get("/")
    def index():
        if not (DIST / "index.html").is_file():
            return {"error": "Cannot find frontend"}, 503

        return send_from_directory(DIST, "index.html")

    @bp.get("/favicon.svg")
    def favicon():
        return send_from_directory(DIST, "favicon.svg")

    return bp

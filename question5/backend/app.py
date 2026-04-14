import os
from flask import Flask, jsonify, request, send_from_directory
from utils import load_and_prepare_data, apply_filters, build_summary, build_table, build_analysis

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, template_folder=FRONTEND_DIR)

DATAFRAME = load_and_prepare_data()


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/analysis-page")
def analysis_page():
    return send_from_directory(FRONTEND_DIR, "analysis.html")


@app.route("/app.js")
def serve_js():
    return send_from_directory(FRONTEND_DIR, "app.js")


@app.route("/style.css")
def serve_css():
    return send_from_directory(FRONTEND_DIR, "style.css")


@app.route("/api/filters")
def filters():
    df = DATAFRAME

    return jsonify({
        "years": sorted(df["year"].dropna().unique().tolist()),
        "months": sorted(df["month"].dropna().unique().tolist()),
        "states": sorted(df["state"].dropna().unique().tolist()),
    })


@app.route("/api/summary")
def summary():
    filtered = apply_filters(DATAFRAME, request.args)
    return jsonify(build_summary(filtered))


@app.route("/api/table")
def table():
    filtered = apply_filters(DATAFRAME, request.args)

    try:
        page = int(request.args.get("page", 1))
    except ValueError:
        page = 1

    try:
        page_size = int(request.args.get("pageSize", 20))
    except ValueError:
        page_size = 20

    page = max(page, 1)
    page_size = max(page_size, 1)

    return jsonify(build_table(filtered, page=page, page_size=page_size))


@app.route("/api/analysis")
def analysis():
    filtered = apply_filters(DATAFRAME, request.args)
    return jsonify(build_analysis(filtered))


if __name__ == "__main__":
    app.run(debug=True)
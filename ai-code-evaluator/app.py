from flask import Flask, render_template, request
import os
import requests
from evaluator import evaluate_code

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None

    if request.method == "POST":
        code = ""

        github_url = request.form.get("github_url", "").strip()
        file = request.files.get("code_file")

        if github_url:
            try:
                raw_url = github_url.replace("github.com", "raw.githubusercontent.com").replace("/blob/", "/")
                res = requests.get(raw_url, timeout=10)
                if res.status_code == 200:
                    code = res.text
                else:
                    error = "❌ Failed to fetch code from GitHub (check URL)."
            except Exception:
                error = "❌ Error fetching GitHub file."

        elif file and file.filename.endswith(".py"):
            path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(path)
            with open(path, "r", encoding="utf-8") as f:
                code = f.read()
        else:
            error = "⚠️ Upload a .py file or provide a GitHub file URL."

        if code.strip():
            result = evaluate_code(code)

    return render_template("index.html", result=result, error=error)


if __name__ == "__main__":
    app.run(debug=True)

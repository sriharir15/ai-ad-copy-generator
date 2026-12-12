from flask import Flask, render_template, request
from generator import PLATFORMS, ab_variants, analyze_competitor

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():
    form, ads, rival, error = request.form, [], None, None
    if request.method == "POST":
        try:
            ads = ab_variants(
                form.get("product", ""), form.get("platform", "google_ads"),
                benefit=form.get("benefit", ""), problem=form.get("problem", ""),
                keywords=form.get("keywords", ""), discount=form.get("discount", ""))
            if form.get("competitor", "").strip():
                rival = analyze_competitor(form["competitor"])
        except ValueError as e:
            error = str(e)
    return render_template("index.html", form=form, ads=ads, rival=rival,
                           error=error, platforms=PLATFORMS)


if __name__ == "__main__":
    app.run()

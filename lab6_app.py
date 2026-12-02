from flask import Flask, render_template_string, request
import requests
import requests_cache

requests_cache.install_cache(
    "crime_api_cache",
    backend="sqlite",
    expire_after=36000,
)

app = Flask(__name__)

DEFAULT_LAT = "51.52369"
DEFAULT_LNG = "-0.0395857"
DEFAULT_DATE = "2026-09"

HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Lab 6 - UK Police Crime Statistics</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 30px; line-height: 1.5; }
    input, button { padding: 6px 10px; margin-right: 8px; }
    table { border-collapse: collapse; margin-top: 12px; min-width: 360px; }
    th, td { border: 1px solid #ccc; padding: 6px 12px; text-align: left; }
    th { background: #f4f4f4; }
    .error { color: #b00020; font-weight: bold; }
  </style>
</head>
<body>
  <h1>UK Police Street-Level Crime Statistics</h1>
  <form method="get">
    <label>Latitude: <input type="text" name="lat" value="{{ lat }}"></label>
    <label>Longitude: <input type="text" name="lng" value="{{ lng }}"></label>
    <label>Date (YYYY-MM): <input type="text" name="date" value="{{ date }}"></label>
    <button type="submit">Load Data</button>
  </form>

  {% if error %}
    <p class="error">{{ error }}</p>
  {% else %}
    <p><strong>Location:</strong> ({{ lat }}, {{ lng }}) | <strong>Date:</strong> {{ date }} | <strong>Total Crimes:</strong> {{ total_crimes }}</p>

    <h2>Crime Category Statistics</h2>
    <table>
      <tr><th>Category</th><th>Count</th></tr>
      {% for cat_name, count in category_rows %}
        <tr><td>{{ cat_name }}</td><td>{{ count }}</td></tr>
      {% endfor %}
    </table>

    <h2>Crime Outcome Statistics</h2>
    <table>
      <tr><th>Outcome</th><th>Count</th></tr>
      {% for outcome_name, count in outcome_rows %}
        <tr><td>{{ outcome_name }}</td><td>{{ count }}</td></tr>
      {% endfor %}
    </table>
  {% endif %}
</body>
</html>
"""

@app.route("/")
def index():
    lat = request.args.get("lat", DEFAULT_LAT).strip() or DEFAULT_LAT
    lng = request.args.get("lng", DEFAULT_LNG).strip() or DEFAULT_LNG
    date = request.args.get("date", DEFAULT_DATE).strip() or DEFAULT_DATE

    crimes_url = (
        "https://data.police.uk/api/crimes-street/"
        f"all-crime?lat={lat}&lng={lng}&date={date}"
    )
    categories_url = f"https://data.police.uk/api/crime-categories?date={date}"

    crimes_resp = requests.get(crimes_url, timeout=20)
    if not crimes_resp.ok:
        return render_template_string(
            HTML_TEMPLATE,
            lat=lat, lng=lng, date=date,
            error=f"Crimes request failed: {crimes_resp.status_code} {crimes_resp.reason}"
        )

    cat_resp = requests.get(categories_url, timeout=20)
    if not cat_resp.ok:
        return render_template_string(
            HTML_TEMPLATE,
            lat=lat, lng=lng, date=date,
            error=f"Categories request failed: {cat_resp.status_code} {cat_resp.reason}"
        )

    crimes = crimes_resp.json()
    category_data = cat_resp.json()
    category_names = {item["url"]: item["name"] for item in category_data}

    category_stats = {}
    for crime in crimes:
        cat = crime["category"]
        category_stats[cat] = category_stats.get(cat, 0) + 1

    category_rows = sorted(
        [(category_names.get(k, k), v) for k, v in category_stats.items()],
        key=lambda item: item[1],
        reverse=True,
    )

    outcome_stats = {"No outcome recorded": 0}
    for crime in crimes:
        outcome = crime.get("outcome_status")
        if not outcome:
            outcome_stats["No outcome recorded"] += 1
        else:
            outcome_name = outcome["category"]
            outcome_stats[outcome_name] = outcome_stats.get(outcome_name, 0) + 1

    outcome_rows = sorted(
        outcome_stats.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    return render_template_string(
        HTML_TEMPLATE,
        lat=lat,
        lng=lng,
        date=date,
        total_crimes=len(crimes),
        category_rows=category_rows,
        outcome_rows=outcome_rows,
        error=None,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

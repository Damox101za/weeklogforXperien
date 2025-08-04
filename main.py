from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime, timedelta
import os, json

app = Flask(__name__)
app.secret_key = "your-secret-key"  # Needed for flash messages

LOG_FILE = "data/logs.json"
REPORT_FILE = "reports/weekly_report.txt"

# Ensure folders/files exist
os.makedirs("data", exist_ok=True)
os.makedirs("reports", exist_ok=True)
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w") as f:
        json.dump([], f)

def load_logs():
    with open(LOG_FILE, "r") as f:
        return json.load(f)

def save_logs(logs):
    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)

@app.route("/", methods=["GET", "POST"])
def index():
    logs = load_logs()
    today = datetime.now().strftime("%Y-%m-%d")
    today_logs = [log for log in logs if log["date"] == today]

    if request.method == "POST":
        if len(today_logs) >= 8:
            flash("You have already submitted 8 logs today.", "warning")
            return redirect(url_for("index"))
        activity = request.form.get("activity", "").strip()
        if activity:
            logs.append({
                "date": today,
                "time": datetime.now().strftime("%H:%M:%S"),
                "activity": activity
            })
            save_logs(logs)
            flash("Log added successfully!", "success")
            return redirect(url_for("index"))
        else:
            flash("Please enter an activity.", "danger")

    return render_template("index.html", logs=today_logs, count=len(today_logs), selected_date=today)

@app.route("/generate-report")
def generate_report():
    logs = load_logs()
    today = datetime.now()
    week_ago = today - timedelta(days=6)

    filtered_logs = [log for log in logs if week_ago.strftime('%Y-%m-%d') <= log['date'] <= today.strftime('%Y-%m-%d')]

    grouped = {}
    for log in filtered_logs:
        grouped.setdefault(log["date"], []).append(log["activity"])

    report_text = "WEEKLY ACTIVITY REPORT\n\n"
    for date, acts in sorted(grouped.items()):
        report_text += f"{date}:\n"
        for act in acts:
            report_text += f"  - {act}\n"
        report_text += "\n"

    with open(REPORT_FILE, "w") as f:
        f.write(report_text)

    flash("Weekly report generated successfully!", "info")
    return redirect(url_for("index"))

@app.route("/logs/<date>")
def logs_by_date(date):
    try:
        datetime.strptime(date, "%Y-%m-%d")  # Validate format
    except ValueError:
        flash("Invalid date format. Use YYYY-MM-DD.", "danger")
        return redirect(url_for("index"))

    logs = load_logs()
    selected_logs = [log for log in logs if log["date"] == date]
    return render_template("index.html", logs=selected_logs, count=len(selected_logs), selected_date=date)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)

from flask import Flask, render_template, request, redirect, session
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
from auth import verify_user
import pandas as pd

app = Flask(__name__)
app.secret_key = "crmsecretkey"
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False

# ---------------- GOOGLE SHEETS ----------------
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)
sheet = client.open("Lead_CRM_DB").sheet1
# ------------------------------------------------


# -------- LOGIN --------
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if verify_user(username,password):
            session["user"] = username
            return redirect("/home")
        else:
            return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# -------- HOME --------
# -------- HOME --------
@app.route("/home")
def home():
    if "user" not in session:
        return redirect("/")

    records = sheet.get_all_records()

    total = len(records)

    open_deals = len([r for r in records if r.get("Deal Status") == "Open"])
    won_deals = len([r for r in records if r.get("Deal Status") == "Won"])
    lost_deals = len([r for r in records if r.get("Deal Status") == "Lost"])

    # Conversion Rate Formula
    if (won_deals + lost_deals) > 0:
        conversion_rate = round((won_deals / total) * 100, 2)
    else:   
        conversion_rate = 0
    
    return render_template(
        "home.html",
        total=total,
        open=open_deals,
        won=won_deals,
        lost=lost_deals,
        conversion=conversion_rate,
        user=session["user"]
    )

# -------- ADD LEAD --------
@app.route("/add_lead")
def add_lead():
    if session.get("user") is None:
        return redirect("/")
    return render_template("lead_form.html")


@app.route("/submit", methods=["POST"])
def submit():
    if "user" not in session:
        return redirect("/")

    data = [
        request.form.get("date"),
        request.form.get("company_name"),
        request.form.get("first_name"),
        request.form.get("last_name"),
        request.form.get("designation"),
        request.form.get("email"),
        request.form.get("linkedin"),
        request.form.get("website"),
        request.form.get("industry"),
        request.form.get("country"),
        request.form.get("state"),
        request.form.get("city"),
        request.form.get("employee_size"),
        request.form.get("company_growth"),
        request.form.get("lead_source"),
        request.form.get("lead_type"),
        request.form.get("funnel_stage"),
        request.form.get("stage_order"),
        request.form.get("deal_status"),
        request.form.get("followup_days"),
        request.form.get("lost_reason")
    ]

    sheet.append_row(data)
    return redirect("/home")


# -------- DASHBOARD --------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    records = sheet.get_all_records()

    if not records:
        return render_template("dashboard.html",
                               total=0,
                               open=0,
                               closed=0,
                               source={},
                               funnel={},
                               leadtype={})

    df = pd.DataFrame(records)

    total = len(df)

    open_deals = len(df[df.get("Deal Status") == "Open"]) if "Deal Status" in df.columns else 0
    closed_deals = len(df[df.get("Deal Status") == "Won"]) if "Deal Status" in df.columns else 0

    source_count = df["Lead Source"].value_counts().to_dict() if "Lead Source" in df.columns else {}
    funnel_count = df["Funnel Stage"].value_counts().to_dict() if "Funnel Stage" in df.columns else {}
    lead_type_count = df["Lead Type"].value_counts().to_dict() if "Lead Type" in df.columns else {}

    return render_template("dashboard.html",
                           total=total,
                           open=open_deals,
                           closed=closed_deals,
                           source=source_count,
                           funnel=funnel_count,
                           leadtype=lead_type_count)

if __name__ == "__main__":
    app.run(debug=True, port=5050)
    
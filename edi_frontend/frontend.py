
"""House Price Prediction AI frontend.
Runs on port 5001 and calls your existing API.
Your app.py and ML model are not imported or modified.
"""

import csv
import json
import os
import sqlite3
import urllib.error
import urllib.request

from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, render_template, request


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE = Path(__file__).parent

API_URL = os.environ.get(
    "EDI_API_URL",
    "http://127.0.0.1:5000"
)

# Vercel has a read-only deployment filesystem.
# Use /tmp on Vercel and the local data folder on your PC.
if os.environ.get("VERCEL"):
    DB = Path("/tmp/frontend.db")
else:
    DB = BASE / "data" / "frontend.db"

DATASET = BASE / "data" / "dataset.csv"
METRICS = BASE / "model_metrics.json"


app = Flask(__name__)
app.json.sort_keys = False


FIELDS = (
    "property_type",
    "location",
    "city",
    "baths",
    "bedrooms",
    "Area_in_Marla"
)


# Used only when data/dataset.csv is missing
DEFAULT_OPTIONS = {
    "property_types": ["House", "Flat"],
    "cities": {
        "Lahore": [
            "DHA Defence",
            "Bahria Town",
            "Johar Town"
        ],
        "Karachi": [
            "DHA Defence",
            "Bahria Town Karachi",
            "Gulshan-e-Iqbal"
        ],
        "Islamabad": [
            "DHA Defence",
            "Bahria Town",
            "F-7"
        ],
    },
}


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    # Create database directory if it does not exist.
    DB.parent.mkdir(parents=True, exist_ok=True)

    with closing(db()) as con, con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS history(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created TEXT,
                property_type TEXT,
                location TEXT,
                city TEXT,
                bedrooms INTEGER,
                baths INTEGER,
                area REAL,
                price REAL
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS profile(
                id INTEGER PRIMARY KEY,
                data TEXT
            )
        """)


def history_rows():
    with closing(db()) as con:
        return [
            dict(row)
            for row in con.execute(
                "SELECT * FROM history ORDER BY id DESC"
            )
        ]


# --------------------------------------------------
# DATASET
# --------------------------------------------------

def dataset_rows():
    """Read data/dataset.csv."""

    if not DATASET.exists():
        return []

    rows = []

    with open(
        DATASET,
        newline="",
        encoding="utf-8-sig"
    ) as f:

        for r in csv.DictReader(f):

            r = {
                (k or "").strip().lower(): (v or "").strip()
                for k, v in r.items()
            }

            try:
                rows.append({
                    "type": r["property_type"],
                    "city": r["city"],
                    "location": r["location"],
                    "area": float(r["area_in_marla"]),
                    "price": float(r["price"]),
                    "year": (
                        r.get("date_added", "")[-4:]
                        if "/" in r.get("date_added", "")
                        else r.get("date_added", "")[:4]
                    ),
                })

            except (KeyError, ValueError):
                continue

    return rows


def group_avg(rows, key):
    groups = defaultdict(list)

    for r in rows:
        groups[key(r)].append(r["price"])

    return {
        k: sum(v) / len(v)
        for k, v in groups.items()
    }


# --------------------------------------------------
# USER PROFILE
# --------------------------------------------------

def load_profile():

    with closing(db()) as con:
        row = con.execute(
            "SELECT data FROM profile WHERE id=1"
        ).fetchone()

    base = {
        "name": "INAM Ullah",
        "email": "",
        "phone": "",
        "city": "Lahore",
        "role": "Lead Developer"
    }

    if row:
        base.update(json.loads(row["data"]))

    return base


@app.context_processor
def inject_profile():
    return {"profile": load_profile()}


# --------------------------------------------------
# PAGE RENDERING
# --------------------------------------------------

def page(name, title):
    return render_template(
        f"{name}.html",
        active=name,
        title=title
    )


@app.get("/")
def dashboard():
    return page("dashboard", "Dashboard")


@app.get("/predict")
def predict():
    return page("predict", "Price Prediction")


@app.get("/analytics")
def analytics():
    return page("analytics", "Analytics")


@app.get("/performance")
def performance():
    return page("performance", "Model Performance")


@app.get("/history")
def history():
    return page("history", "Prediction History")


@app.get("/about")
def about():
    return page("about", "About")


@app.get("/profile")
def profile_page():
    return page("profile", "User Profile")


# --------------------------------------------------
# API: OPTIONS
# --------------------------------------------------

@app.get("/api/options")
def options():

    rows = dataset_rows()

    if not rows:
        return jsonify({
            **DEFAULT_OPTIONS,
            "sample": True
        })

    cities = defaultdict(set)

    for r in rows:
        cities[r["city"]].add(r["location"])

    return jsonify({
        "property_types": sorted({
            r["type"] for r in rows
        }),
        "cities": {
            city: sorted(locations)
            for city, locations in sorted(cities.items())
        },
        "sample": False
    })


# --------------------------------------------------
# API: PRICE PREDICTION
# --------------------------------------------------

@app.post("/api/predict")
def api_predict():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(
            error="JSON body required"
        ), 400

    missing = [
        f for f in FIELDS
        if str(data.get(f, "")).strip() == ""
    ]

    if missing:
        return jsonify(
            error="Missing: " + ", ".join(missing)
        ), 400

    try:
        payload = {
            k: str(data[k]).strip()
            for k in (
                "property_type",
                "location",
                "city"
            )
        }

        payload["baths"] = int(data["baths"])
        payload["bedrooms"] = int(data["bedrooms"])

        area = float(data["Area_in_Marla"])

        payload["Area_in_Marla"] = (
            int(area) if area.is_integer() else area
        )

        if not (
            0 < area <= 1000
            and 0 <= payload["baths"] <= 20
            and 0 <= payload["bedrooms"] <= 20
        ):
            raise ValueError

    except (TypeError, ValueError):
        return jsonify(
            error="Bedrooms, baths or area is out of range"
        ), 400

    req = urllib.request.Request(
        API_URL + "/predict",
        json.dumps(payload).encode(),
        {
            "Content-Type": "application/json"
        }
    )

    try:
        with urllib.request.urlopen(
            req,
            timeout=20
        ) as res:
            result = json.load(res)

        price = float(result["predicted_price"])

    except urllib.error.HTTPError as e:
        return jsonify(
            error=(
                f"Prediction API returned error {e.code}. "
                "Check the backend."
            )
        ), 502

    except (urllib.error.URLError, TimeoutError):
        return jsonify(
            error=(
                f"Cannot reach the prediction API at {API_URL}. "
                "Check the backend API URL."
            )
        ), 503

    except (ValueError, KeyError, TypeError):
        return jsonify(
            error="Prediction API sent an unexpected response"
        ), 502

    # Save prediction history
    with closing(db()) as con, con:
        con.execute(
            """
            INSERT INTO history(
                created,
                property_type,
                location,
                city,
                bedrooms,
                baths,
                area,
                price
            )
            VALUES(?,?,?,?,?,?,?,?)
            """,
            (
                datetime.now().isoformat(timespec="seconds"),
                payload["property_type"],
                payload["location"],
                payload["city"],
                payload["bedrooms"],
                payload["baths"],
                area,
                price
            )
        )

    return jsonify(
        predicted_price=price,
        currency=result.get("currency", "PKR")
    )


# --------------------------------------------------
# API: HISTORY
# --------------------------------------------------

@app.get("/api/history")
def api_history():
    return jsonify(history_rows())


@app.delete("/api/history/<int:item_id>")
def api_delete(item_id):

    with closing(db()) as con, con:
        con.execute(
            "DELETE FROM history WHERE id=?",
            (item_id,)
        )

    return jsonify(ok=True)


# --------------------------------------------------
# API: DASHBOARD STATISTICS
# --------------------------------------------------

@app.get("/api/stats")
def api_stats():

    rows = history_rows()

    cities = Counter(
        r["city"] for r in rows
    )

    return jsonify(
        total=len(rows),

        average=(
            sum(r["price"] for r in rows) / len(rows)
            if rows else 0
        ),

        popular=(
            cities.most_common(1)[0][0]
            if cities else None
        ),

        by_city=group_avg(
            rows,
            lambda r: r["city"]
        ),

        types=Counter(
            r["property_type"] for r in rows
        ),

        trend=[
            {
                "label": r["created"][5:10],
                "value": r["price"]
            }
            for r in rows[:10][::-1]
        ],

        recent=rows[:5]
    )


# --------------------------------------------------
# API: ANALYTICS
# --------------------------------------------------

@app.get("/api/analytics")
def api_analytics():

    rows = dataset_rows()

    if not rows:
        return jsonify(
            sample=True,

            city={
                "Lahore": 32.5e6,
                "Karachi": 28.7e6,
                "Islamabad": 25.1e6
            },

            types={
                "House": 60,
                "Flat": 40
            },

            trend={
                "2021": 21e6,
                "2022": 25e6,
                "2023": 28e6,
                "2024": 31e6,
                "2025": 32.5e6
            },

            area={
                "Up to 5": 14e6,
                "6-10": 24e6,
                "11-20": 38e6,
                "20+": 70e6
            }
        )

    def bucket(r):
        a = r["area"]

        if a <= 5:
            return "Up to 5"
        elif a <= 10:
            return "6-10"
        elif a <= 20:
            return "11-20"
        else:
            return "20+"

    area = group_avg(rows, bucket)

    trend = group_avg(
        [
            r for r in rows
            if r["year"].isdigit()
        ],
        lambda r: r["year"]
    )

    return jsonify(
        sample=False,

        city=group_avg(
            rows,
            lambda r: r["city"]
        ),

        types=Counter(
            r["type"] for r in rows
        ),

        trend=dict(sorted(trend.items())),

        area={
            k: area[k]
            for k in (
                "Up to 5",
                "6-10",
                "11-20",
                "20+"
            )
            if k in area
        }
    )


# --------------------------------------------------
# API: MODEL METRICS
# --------------------------------------------------

@app.get("/api/metrics")
def api_metrics():

    try:
        return jsonify(
            json.loads(
                METRICS.read_text(encoding="utf-8")
            )
        )

    except (OSError, ValueError):
        return jsonify(models=[])


# --------------------------------------------------
# API: UPDATE PROFILE
# --------------------------------------------------

@app.post("/api/profile")
def api_profile():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(
            error="JSON body required"
        ), 400

    clean = {
        k: str(data.get(k, "")).strip()[:100]
        for k in (
            "name",
            "email",
            "phone",
            "city",
            "role"
        )
    }

    if not clean["name"]:
        return jsonify(
            error="Name is required"
        ), 400

    with closing(db()) as con, con:
        con.execute(
            """
            INSERT OR REPLACE INTO profile(id,data)
            VALUES(1,?)
            """,
            (json.dumps(clean),)
        )

    return jsonify(ok=True)


# --------------------------------------------------
# INITIALIZE DATABASE
# --------------------------------------------------

init_db()


# --------------------------------------------------
# LOCAL DEVELOPMENT
# --------------------------------------------------

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False
    )

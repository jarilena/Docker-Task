import os
import time
import redis
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from flask import Flask, render_template
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

cache = redis.Redis(
    host=os.getenv("REDISHOST", "redis"),
    port=6379,
    password=os.getenv("REDISPASSWORD", ""),
    decode_responses=True
)

def get_hit_count():
    retries = 10
    while True:
        try:
            return cache.incr("hits")
        except redis.exceptions.ConnectionError:
            if retries == 0:
                return "Redis nicht erreichbar"
            retries -= 1
            time.sleep(0.5)

@app.route("/")
def home():
    count = get_hit_count()
    return render_template("hello.html", count=count)

@app.route("/titanic")
def titanic():
    csv_path = os.path.join(app.root_path, "static", "titanic.csv")
    chart_path = os.path.join(app.root_path, "static", "survivors_by_sex.png")

    df = pd.read_csv(csv_path)
    first_rows = df.head().to_html(classes="data-table", index=False)

    survived_df = df[df["Survived"] == 1]
    counts = survived_df["Sex"].value_counts()

    men_survived = counts.get("male", 0)
    women_survived = counts.get("female", 0)

    plt.figure(figsize=(6, 4))
    plt.bar(["Männer", "Frauen"], [men_survived, women_survived], color=["steelblue", "lightcoral"])
    plt.title("Überlebende nach Geschlecht")
    plt.ylabel("Anzahl")
    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()

    return render_template(
        "titanic.html",
        table=first_rows
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80, debug=True)

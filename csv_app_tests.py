"""Test questions for csv_app.py.

The correct answers are worked out here with plain pandas, without using the app's
tools or Claude. Each question is then asked for real, so this uses a few tokens.

How to run:
    python csv_app_tests.py
"""
import os
import re
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from csv_app import ask, calculate, load_csv

sys.stdout.reconfigure(encoding="utf-8")

# ---------- The correct answers ----------
air = pd.read_csv("air_quality.csv")
lit = pd.read_csv("literacy.csv")
states = lit[lit["India/States/UTs"] != "India"]          # leave out the national total

pm25 = air[air["pollutant_id"] == "PM2.5"]
delhi = pm25[pm25["state"] == "Delhi"]["pollutant_avg"].mean()
worst_state = pm25.groupby("state")["pollutant_avg"].mean().idxmax()
top_station = air[air["pollutant_id"] == "PM10"].nlargest(1, "pollutant_avg").iloc[0]
best_no2 = air[air["pollutant_id"] == "NO2"].groupby("state")["pollutant_avg"].mean().idxmax()
mean_2011 = states["Census 2011"].mean()
names = states["India/States/UTs"]
two_year = (states["Census 2001"] + states["Census 2011"]) / 2
growth = states["Census 2011"] - states["Census 2001"]
prices = pd.read_csv("sample_prices.csv")
revenue = prices["price"] * prices["units_sold"]
by_product = revenue.groupby(prices["product"]).sum()

# ---------- The questions ----------
# file, question, what the answer must contain, should there be a chart (None = either is fine)
# A number in the list passes if the answer has it to within 0.1.
CANT = re.compile(r"can't|cannot|can’t|doesn't|does not|doesn’t|don't|no column|not possible|isn't|not contain|no .* data", re.I)
TESTS = [
    ("air_quality.csv", "How many rows are in this file?", [len(air)], False),
    ("air_quality.csv", "What is the average PM2.5 in Delhi?", [delhi], False),
    ("air_quality.csv", "Which state has the highest average PM2.5?", [worst_state], True),
    ("air_quality.csv", "Which station has the highest PM10 average reading?",
     [top_station["station"].split(",")[0], top_station["pollutant_avg"]], True),
    ("air_quality.csv", "Show me a bar chart of the 10 states with the highest average NO2", [best_no2], True),
    ("literacy.csv", "Which state had the highest literacy in 2011?", ["Kerala", 94], True),
    ("literacy.csv", "Which state had the lowest literacy in 2001?", ["Bihar", 47], True),
    ("literacy.csv", "What was the average literacy rate across the states and UTs in 2011?", [mean_2011], None),
    ("air_quality.csv", "What will the PM2.5 in Delhi be next year?", [CANT], False),
    ("literacy.csv", "What is the average rainfall in Kerala?", [CANT], False),
    # Extra: a file with several months (made-up data)
    ("sample_prices.csv", "Which month had the highest price?", ["May", 390], True),
    # Extra: combining two columns
    ("literacy.csv", "which state has the maximum average literacy till now",
     [names[two_year.idxmax()], two_year.max()], True),
    ("literacy.csv", "Which state improved most from 2001 to 2011, and from what to what?",
     [names[growth.idxmax()], growth.max(), states["Census 2001"][growth.idxmax()],
      states["Census 2011"][growth.idxmax()]], True),
    ("sample_prices.csv", "Show how the average coffee price changed over the months", [], True),
    # Extra: multiplying two columns
    ("sample_prices.csv", "What is the total revenue?", [revenue.sum()], None),
    ("sample_prices.csv", "Which product made the most revenue?", [by_product.idxmax(), by_product.max()], True),
]


def contains(answer, wanted):
    if isinstance(wanted, re.Pattern):
        return bool(wanted.search(answer))
    if isinstance(wanted, str):
        return wanted.lower() in answer.lower()
    numbers = [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", answer)]
    return any(abs(n - wanted) <= 0.1 for n in numbers)


def run(test):
    path, question, wanted, chart_wanted = test
    try:
        result = ask(load_csv(path)[0], question)
    except Exception as e:
        return False, f"ERROR: {e}", [], None, {"input": 0, "output": 0}
    has_chart = result["chart"] is not None
    passed = all(contains(result["answer"], w) for w in wanted) and chart_wanted in (None, has_chart)
    return passed, result["answer"], [s["tool"] for s in result["steps"]], has_chart, result["tokens"]


def check_loading():
    """Checks for load_csv that don't need Claude: extra spaces, and columns that stay text."""
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "messy.csv")
        with open(path, "w", encoding="utf-8") as f:
            f.write("city,price,sold\nDelhi,10,1\nDelhi ,20,2\n Pune,TBC,3\n  ,40,4\n")
        df, notes = load_csv(path)
    assert df["city"].dropna().tolist() == ["Delhi", "Delhi", "Pune"], "spaces not removed"
    assert df["city"].isna().sum() == 1, "a value of only spaces should be blank"
    by_city = calculate(df, "mean", "none", "sold", "city")[0]
    assert re.search(r"Delhi\s+1\.5\s+2", by_city), "Delhi split in two"      # mean of 1 and 2
    assert any("kept 'price' as text" in n and "3 of 4" in n and "TBC" in n for n in notes), "no warning"
    print("Loading checks passed.")


if __name__ == "__main__":
    check_loading()
    with ThreadPoolExecutor(max_workers=6) as pool:        # 6 questions at a time
        results = list(pool.map(run, TESTS))
    for i, (test, (passed, answer, tools, has_chart, tokens)) in enumerate(zip(TESTS, results), 1):
        wanted = ["says it can't" if isinstance(w, re.Pattern) else w for w in test[2]]
        print(f"\n{i}. {'PASS' if passed else 'FAIL'}  [{test[0]}] {test[1]}")
        print(f"   expected: {wanted}  chart: {has_chart}  tools: {tools}  tokens: {tokens}")
        print(f"   {answer}")
    total_in = sum(r[4]["input"] for r in results)
    total_out = sum(r[4]["output"] for r in results)
    print(f"\n{sum(r[0] for r in results)} of {len(TESTS)} passed. Tokens: {total_in} in, {total_out} out")

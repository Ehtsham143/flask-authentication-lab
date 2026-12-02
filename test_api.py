import requests
from pprint import pprint

date_str = "2026-09"
url = (
    "https://data.police.uk/api/crimes-street/"
    f"all-crime?lat=51.52369&lng=-0.0395857&date={date_str}"
)

response = requests.get(url, timeout=20)
if response.ok:
    crimes = response.json()
    print("Number of incidents:", len(crimes))
    pprint(crimes[:3])
else:
    print("Request failed:", response.status_code, response.reason)
    raise SystemExit(1)

# Task 2: Retrieve crime categories for the same month
categories_url = f"https://data.police.uk/api/crime-categories?date={date_str}"
category_response = requests.get(categories_url, timeout=20)
if category_response.ok:
    category_data = category_response.json()
else:
    raise RuntimeError(
        "Could not retrieve categories: "
        + str(category_response.status_code)
    )

# Map category URL values to readable category names
category_names = {
    item["url"]: item["name"] for item in category_data
}

# Count incidents by category
category_stats = {}
for crime in crimes:
    category = crime["category"]
    category_stats[category] = category_stats.get(category, 0) + 1

print("\n--- Crime Category Statistics ---")
for category, count in category_stats.items():
    print(category_names.get(category, category), count)

# Exercise 1: Descending order, highest category, and total count
sorted_categories = sorted(
    category_stats.items(),
    key=lambda item: item[1],
    reverse=True
)

print("\n--- Exercise 1: Descending Order ---")
for category, count in sorted_categories:
    print(f"{category_names.get(category, category)}: {count}")

total_counted = sum(category_stats.values())
if sorted_categories:
    top_cat_slug, top_cat_count = sorted_categories[0]
    top_cat_name = category_names.get(top_cat_slug, top_cat_slug)
    print(f"\nHighest category: {top_cat_name} ({top_cat_count})")
print(f"Total incidents counted across all categories: {total_counted}")

# Task 3: Analyse Crime Outcomes
outcome_stats = {"No outcome recorded": 0}
for crime in crimes:
    outcome = crime.get("outcome_status")
    if not outcome:
        outcome_stats["No outcome recorded"] += 1
    else:
        outcome_name = outcome["category"]
        outcome_stats[outcome_name] = outcome_stats.get(outcome_name, 0) + 1

print("\n--- Task 3: Crime Outcome Statistics ---")
for outcome, count in outcome_stats.items():
    print(outcome, count)

# Exercise 2: Most frequent outcome, no-outcome %, and explanation
most_frequent_outcome, most_frequent_count = max(
    outcome_stats.items(),
    key=lambda item: item[1]
)
no_outcome_count = outcome_stats.get("No outcome recorded", 0)
no_outcome_pct = (no_outcome_count / len(crimes) * 100) if crimes else 0.0

print("\n--- Exercise 2: Outcome Analysis ---")
print(
    f"Most frequently occurring outcome: {most_frequent_outcome} "
    f"({most_frequent_count})"
)
print(
    f"Percentage with no outcome recorded: {no_outcome_pct:.2f}% "
    f"({no_outcome_count}/{len(crimes)})"
)
print(
    "Why recorded outcomes can be fewer than total crimes: Some crimes "
    "(such as anti-social behaviour) do not have a police investigation "
    "outcome_status, or investigations are still ongoing / not yet "
    "updated in the API dataset."
)

import random
from bs4 import BeautifulSoup

from experiments.connect import BASE_URL

def set_random_preferences(session, num_prefs=5, silent=True):
    # Step 1: GET the preferences page
    response = session.get(f"{BASE_URL}/pref")

    # Step 2: Parse categories from HTML
    soup = BeautifulSoup(response.text, "html.parser")

    categories = []
    for checkbox in soup.find_all("input", {"name": "category"}):
        categories.append(checkbox.get("value"))

    if len(categories) < num_prefs:
        #print(response.url)
        #print(response.text[:500])
        raise ValueError("Not enough categories to choose from")

    # Step 3: randomly select categories
    selected = random.sample(categories, num_prefs)

    # Step 4: build POST data
    data = []

    for cat in selected:
        # add checkbox values (can repeat same key)
        data.append(("category", cat))

        # assign random interest level (1–3)
        interest_level = str(random.randint(1, 3))
        data.append((f"interest_{cat}", interest_level))

    # Step 5: POST back to /pref
    post_response = session.post(f"{BASE_URL}/pref", data=data)

    if not silent:
        print("Selected categories:", selected)
        print("Status Code:", post_response.status_code)
        print("Response URL:", post_response.url)

    if post_response.status_code != 200:
        print("Status Code:", post_response.status_code)

    return post_response
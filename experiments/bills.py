import requests
from experiments.connect import BASE_URL


def look_at_bills(session, silent=True):
    response = session.get(f"{BASE_URL}/admin/bills")

    if not silent:
        print("Status Code:", response.status_code)
        print("Response URL:", response.url)
        print("Response Text:", response.text)

    if response.status_code != 200:
        print("Status Code:", response.status_code)

if __name__ == "__main__":
    session = requests.Session()
    look_at_bills(session, silent=False)
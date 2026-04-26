import requests
from experiments.connect import BASE_URL

def register(session, username, pwd, email, phone, silent=True):
    # Optional: first GET the register page (not always required, but useful if CSRF is added later)
    session.get(f"{BASE_URL}/register")

    # Data to send (must match your Flask form field names)
    data = {
        "username": username,
        "password": pwd,
        "email": email,
        "phone": phone
    }

    # Send POST request to register
    response = session.post(f"{BASE_URL}/register", data=data)

    # Print results
    if not silent:
        print("Status Code:", response.status_code)
        print("Response URL:", response.url)
        print("Response Text:", response.text)

    if response.status_code != 200:
        print("Status Code:", response.status_code)

def login(session, username, pwd, silent=True):
    # Optional: GET login page first (useful if CSRF is added later)
    session.get(f"{BASE_URL}/login")

    data = {
        "username": username,
        "password": pwd
    }

    response = session.post(f"{BASE_URL}/login", data=data)

    if not silent:
        print("Status Code:", response.status_code)
        print("Response URL:", response.url)
        print("Response Text:", response.text)

    if response.status_code != 200:
        print("Status Code:", response.status_code)

    return response

if __name__ == "__main__":
    session = requests.Session()
    register(session, "1", "2", "lucasjamesnavarro@gmail.com", "314-285-2963", silent=False)
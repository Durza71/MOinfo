import requests
from multiprocessing import Pool, cpu_count
from experiments.auth import register, login
from experiments.bills import look_at_bills
import config.servers as config
from kafka import KafkaProducer
import json

import os
import shutil

import time

from database.setup_database import setup_database
from kafka_server.restart import restart
from retreivers.missouri_house_retreiver import seed_database
from server.app import start_app

from backend.application import start_backend

from experiments.preferences import set_random_preferences

def email_experiment(num_users):
    setup_experiment()
    for i in range(num_users):
        create_user(i)
    start_backend()

def create_user(i):
    session = requests.Session()
    register(
        session,
        f"User_{i}",
        "12345",
        f"lucasjamesnavarro@gmail.com",   # avoid duplicate email issues
        f"555000{i:04d}"           # avoid duplicate phone issues
    )
    login(session, f"User_{i}", "12345")
    set_random_preferences(session)

def user_creations_experiment(num_users):
    #num_processes = min(cpu_count(), num_users)
    setup_experiment()
    with Pool(processes=20) as pool:
        pool.map(create_user, range(num_users))

def look_at_page(i):
    session = requests.Session()
    look_at_bills(session)

def user_bill_access_experiment(num_users):
    setup_experiment()
    with Pool(processes=20) as pool:
        pool.map(look_at_page, range(num_users))

def user_activity(i):
    session = requests.Session()
    register(
        session,
        f"User_{i}",
        "12345",
        f"lucasjamesnavarro@gmail.com",
        f"555000{i:04d}"
    )

    login(session, f"User_{i}", "12345")

    set_random_preferences(session)

    for i in range(5):
        look_at_bills(session)
        time.sleep(10)

def full_experiment(num_users):
    setup_experiment()
    with Pool(processes=20) as pool:
        results = [
            pool.apply_async(user_activity, (i,))
            for i in range(num_users)
        ]

        start_backend()  # runs while workers are still executing

        # optionally wait later
        for r in results:
            r.wait()

def setup_experiment():
    shutil.copy("database/basedatabase.db", "database/database.db")
    #Start Flask Server
    #start_app()

def exp1_control():
    email_experiment(10)

def exp2_control():
    user_creations_experiment(10)

def exp3_control():
    user_bill_access_experiment(10)

def exp4_control():
    full_experiment(10)

def create_virgin_database():
    setup_database()
    producer = KafkaProducer(
        bootstrap_servers=config.KAFKA_SERVER,
        value_serializer=lambda v: json.dumps(v).encode("utf-8")  # serialize Python dict -> JSON bytes
    )
    seed_database(producer)
    os.rename("database/database.db", "database/basedatabase.db")
    


if __name__ == "__main__":
    full_experiment(125)
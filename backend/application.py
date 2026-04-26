import subprocess
import time
from tracing.setup import setup_tracing, traced
from kafka import KafkaConsumer
import config.servers as config
from config.experiment import experimenting
import json

# List your consumer scripts
services = [
    "backend/clock.py",
    "retreivers/missouri_house_retreiver.py",
    #"retreivers/missouri_senate_retreiver.py",
    "notifications/notifications.py",
    "notifications/emails.py",
]

consumer = KafkaConsumer(
    "Shutdown",
    bootstrap_servers=config.KAFKA_SERVER,
    auto_offset_reset="earliest",
    group_id="control",
    value_deserializer=lambda v: json.loads(v.decode("utf-8"))
)

@traced("Starting Processes")
def start_all():
    processes = []
    print("Starting Kafka services...")

    for service in services:
        print(f"Launching {service}...")
        p = subprocess.Popen(["python", service])#,
        #                    stdout=subprocess.PIPE,   # capture standard output
        #                    stderr=subprocess.PIPE,   # capture error output
        #                    text=True
        #)
        processes.append(p)

    print(f"{len(processes)} services started.\n")

    return processes

@traced("Monitoring Processes")
def monitor_processes(processes):
    print("Monitoring processes (Ctrl+C to exit)...")

    try:
        while True:
            for i, p in enumerate(processes):
                if p.poll() is not None:   # process crashed
                    processes[i] = subprocess.Popen(["python", services[i]])
                else:
                    pass
            time.sleep(2)
    except KeyboardInterrupt:
        print("\nStopping consumers...")
        for p in processes:
            p.terminate()
        print("All consumers stopped.")

def start_backend():
    setup_tracing(service_name="MOinfo-backend")
    processes = start_all()
    if experimenting:
        for msg in consumer:
                print("\nReceived Shutdown")
                for p in processes:
                    p.terminate()
                print("All consumers stopped.")
                return
    monitor_processes(processes)
    

if __name__ == "__main__":
    start_backend()
    
    




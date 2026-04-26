import subprocess
import os
import sys
import time

from config.kafka import POD_NAME, COMPOSE_FILE


def run(cmd):
    """Run command safely; never crash on cleanup failures."""
    print("Running:", " ".join(cmd))
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        # Log but don't crash (cleanup should be best-effort)
        print(f"Command failed (ignored): {e}")


def cleanup_old_pod():
    print("Cleaning up Kafka environment...")

    # 1. Remove pod (force, ignore if missing)
    run(["podman", "pod", "rm", "-f", POD_NAME])

    # 2. Force remove known containers (fixes your main error)
    run(["podman", "rm", "-f", "kafka_server_kafka_1"])
    run(["podman", "rm", "-f", "kafka_server_zookeeper_1"])

    # 3. Optional: clean any leftovers from compose project
    run(["podman", "container", "prune", "-f"])


def start_kafka_pod():
    if not os.path.exists(COMPOSE_FILE):
        print(f"Error: {COMPOSE_FILE} not found.")
        sys.exit(1)

    print("Starting Kafka stack...")

    # IMPORTANT: force recreate prevents reuse conflicts
    run([
        "podman-compose",
        "-f", COMPOSE_FILE,
        "up",
        "-d",
        "--force-recreate"
    ])

    time.sleep(10)

    print("Current running containers:")
    run(["podman", "ps"])


def restart():
    cleanup_old_pod()
    start_kafka_pod()


if __name__ == "__main__":
    restart()
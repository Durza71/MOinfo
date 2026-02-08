import subprocess
import os
import sys
from shutil import which

COMPOSE_FILE = "docker-compose.yml"
POD_NAME = "pod_kafka_server"
NETWORK_NAME = "kafka_server_default"

IMAGES = [
    "docker.io/confluentinc/cp-zookeeper:7.4.0",
    "docker.io/confluentinc/cp-kafka:7.4.0",
]

def run(cmd, *, check=True):
    """Run a command with logging."""
    print(f"→ {' '.join(cmd)}")
    return subprocess.run(cmd, check=check)

def require_binary(binary):
    if which(binary) is None:
        print(f"Error: '{binary}' not found in PATH")
        sys.exit(1)

def image_exists(image):
    result = subprocess.run(
        ["podman", "image", "exists", image],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return result.returncode == 0

def cleanup_previous_run():
    """
    Remove leftovers from a failed or previous run.
    This prevents:
      - pod already exists
      - container name already in use
      - missing CNI network errors
    """
    print("Cleaning up previous Kafka stack (if any)...")

    # Stop/remove compose stack (ignore errors)
    subprocess.run(
        ["podman-compose", "-f", COMPOSE_FILE, "down"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Remove pod explicitly (ignore errors)
    subprocess.run(
        ["podman", "pod", "rm", "-f", POD_NAME],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Remove broken CNI network config if it exists
    cni_config = os.path.expanduser(f"~/.config/cni/net.d/{NETWORK_NAME}.conflist")
    if os.path.exists(cni_config):
        print(f"Removing stale CNI config: {cni_config}")
        os.remove(cni_config)

def pull_images():
    print("Ensuring images are available...")
    for image in IMAGES:
        if image_exists(image):
            print(f"✓ Image already present: {image}")
        else:
            run(["podman", "pull", image])

def start_kafka():
    if not os.path.exists(COMPOSE_FILE):
        print(f"Error: {COMPOSE_FILE} not found.")
        sys.exit(1)

    # Sanity checks
    require_binary("podman")
    require_binary("podman-compose")

    try:
        pull_images()
        cleanup_previous_run()

        print("Starting Kafka and Zookeeper...")
        run(["podman-compose", "-f", COMPOSE_FILE, "up", "-d"])

        print("\n✅ Kafka and Zookeeper are starting")
        print("   Broker: localhost:9092")
        print("   Check status with: podman ps")

    except subprocess.CalledProcessError as e:
        print("\n Failed to start Kafka stack")
        print("Command failed:", e.cmd)
        sys.exit(1)

if __name__ == "__main__":
    start_kafka()

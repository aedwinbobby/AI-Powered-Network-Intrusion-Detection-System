"""
Generate Mock NSL-KDD Dataset for testing and local zero-config runs.
Generates small KDDTrain+.txt and KDDTest+.txt files with valid structures.
"""

import os
import random
from pathlib import Path

# Ensure paths are correct
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

PROTOCOL_TYPES = ["tcp", "udp", "icmp"]
SERVICES = ["http", "smtp", "ftp", "ssh", "dns", "telnet", "private", "other"]
FLAGS = ["SF", "S0", "REJ", "RSTR", "SH", "RSTO", "S1", "S2", "S3", "OTH"]
ATTACK_LABELS = ["normal", "neptune", "satan", "guess_passwd", "buffer_overflow"]


def generate_row():
    """Generate a single NSL-KDD style row."""
    duration = random.randint(0, 1000)
    protocol_type = random.choice(PROTOCOL_TYPES)
    service = random.choice(SERVICES)
    flag = random.choice(FLAGS)
    src_bytes = random.randint(0, 50000)
    dst_bytes = random.randint(0, 50000)
    land = random.choice([0, 1])
    wrong_fragment = random.choice([0, 1, 3])
    urgent = random.choice([0, 1, 2])
    hot = random.randint(0, 5)
    num_failed_logins = random.randint(0, 3)
    logged_in = random.choice([0, 1])
    num_compromised = random.randint(0, 2)
    root_shell = random.choice([0, 1])
    su_attempted = random.choice([0, 1, 2])
    num_root = random.randint(0, 5)
    num_file_creations = random.randint(0, 2)
    num_shells = random.choice([0, 1])
    num_access_files = random.randint(0, 1)
    num_outbound_cmds = 0
    is_host_login = 0
    is_guest_login = random.choice([0, 1])
    count = random.randint(1, 511)
    srv_count = random.randint(1, 511)
    serror_rate = round(random.uniform(0, 1), 2)
    srv_serror_rate = round(random.uniform(0, 1), 2)
    rerror_rate = round(random.uniform(0, 1), 2)
    srv_rerror_rate = round(random.uniform(0, 1), 2)
    same_srv_rate = round(random.uniform(0, 1), 2)
    diff_srv_rate = round(random.uniform(0, 1), 2)
    srv_diff_host_rate = round(random.uniform(0, 1), 2)
    dst_host_count = random.randint(1, 255)
    dst_host_srv_count = random.randint(1, 255)
    dst_host_same_srv_rate = round(random.uniform(0, 1), 2)
    dst_host_diff_srv_rate = round(random.uniform(0, 1), 2)
    dst_host_same_src_port_rate = round(random.uniform(0, 1), 2)
    dst_host_srv_diff_host_rate = round(random.uniform(0, 1), 2)
    dst_host_serror_rate = round(random.uniform(0, 1), 2)
    dst_host_srv_serror_rate = round(random.uniform(0, 1), 2)
    dst_host_rerror_rate = round(random.uniform(0, 1), 2)
    dst_host_srv_rerror_rate = round(random.uniform(0, 1), 2)

    # Pick a label
    label = random.choice(ATTACK_LABELS)
    difficulty = random.randint(1, 21)

    row = [
        duration, protocol_type, service, flag, src_bytes, dst_bytes,
        land, wrong_fragment, urgent, hot, num_failed_logins, logged_in,
        num_compromised, root_shell, su_attempted, num_root,
        num_file_creations, num_shells, num_access_files, num_outbound_cmds,
        is_host_login, is_guest_login, count, srv_count, serror_rate,
        srv_serror_rate, rerror_rate, srv_rerror_rate, same_srv_rate,
        diff_srv_rate, srv_diff_host_rate, dst_host_count, dst_host_srv_count,
        dst_host_same_srv_rate, dst_host_diff_srv_rate,
        dst_host_same_src_port_rate, dst_host_srv_diff_host_rate,
        dst_host_serror_rate, dst_host_srv_serror_rate, dst_host_rerror_rate,
        dst_host_srv_rerror_rate, label, difficulty
    ]

    return ",".join(map(str, row))


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    train_path = DATA_DIR / "KDDTrain+.txt"
    test_path = DATA_DIR / "KDDTest+.txt"

    print(f"Generating mock data in {DATA_DIR}...")

    with open(train_path, "w") as f:
        for _ in range(500):  # 500 samples
            f.write(generate_row() + "\n")

    with open(test_path, "w") as f:
        for _ in range(200):  # 200 samples
            f.write(generate_row() + "\n")

    print("Mock NSL-KDD dataset generated successfully!")


if __name__ == "__main__":
    main()

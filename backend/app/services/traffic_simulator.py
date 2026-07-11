"""
Traffic Simulator: generates realistic network traffic for demo purposes.
Runs as a background task, feeding predictions into the system.
"""

import asyncio
import json
import random
from datetime import datetime

from backend.app.config import settings
from backend.app.utils.constants import CATEGORICAL_FEATURES, NSL_KDD_COLUMNS
from backend.app.utils.logger import get_logger

logger = get_logger(__name__)

# Realistic value ranges for simulated traffic features
PROTOCOL_TYPES = ["tcp", "udp", "icmp"]
SERVICES = ["http", "smtp", "ftp", "ssh", "dns", "telnet", "private", "other"]
FLAGS = ["SF", "S0", "REJ", "RSTR", "SH", "RSTO", "S1", "S2", "S3", "OTH"]

# Simulated IP ranges
SOURCE_IPS = [f"192.168.1.{i}" for i in range(1, 50)] + [f"10.0.{random.randint(0,5)}.{i}" for i in range(1, 30)]
DEST_IPS = [f"172.16.0.{i}" for i in range(1, 20)] + ["8.8.8.8", "1.1.1.1", "192.168.1.1"]
MALICIOUS_IPS = [f"45.33.{random.randint(0,255)}.{random.randint(1,254)}" for _ in range(10)]


def generate_normal_traffic() -> dict:
    """Generate a normal traffic sample."""
    return {
        "duration": random.randint(0, 500),
        "protocol_type": random.choice(["tcp", "udp"]),
        "service": random.choice(["http", "dns", "smtp", "ssh"]),
        "flag": "SF",
        "src_bytes": random.randint(100, 5000),
        "dst_bytes": random.randint(100, 10000),
        "land": 0, "wrong_fragment": 0, "urgent": 0,
        "hot": random.randint(0, 3), "num_failed_logins": 0,
        "logged_in": 1, "num_compromised": 0, "root_shell": 0,
        "su_attempted": 0, "num_root": 0, "num_file_creations": 0,
        "num_shells": 0, "num_access_files": 0, "num_outbound_cmds": 0,
        "is_host_login": 0, "is_guest_login": 0,
        "count": random.randint(1, 50), "srv_count": random.randint(1, 30),
        "serror_rate": round(random.uniform(0, 0.1), 2),
        "srv_serror_rate": round(random.uniform(0, 0.1), 2),
        "rerror_rate": round(random.uniform(0, 0.1), 2),
        "srv_rerror_rate": round(random.uniform(0, 0.1), 2),
        "same_srv_rate": round(random.uniform(0.8, 1.0), 2),
        "diff_srv_rate": round(random.uniform(0, 0.2), 2),
        "srv_diff_host_rate": round(random.uniform(0, 0.1), 2),
        "dst_host_count": random.randint(1, 255),
        "dst_host_srv_count": random.randint(1, 255),
        "dst_host_same_srv_rate": round(random.uniform(0.5, 1.0), 2),
        "dst_host_diff_srv_rate": round(random.uniform(0, 0.3), 2),
        "dst_host_same_src_port_rate": round(random.uniform(0, 0.5), 2),
        "dst_host_srv_diff_host_rate": round(random.uniform(0, 0.3), 2),
        "dst_host_serror_rate": round(random.uniform(0, 0.1), 2),
        "dst_host_srv_serror_rate": round(random.uniform(0, 0.1), 2),
        "dst_host_rerror_rate": round(random.uniform(0, 0.1), 2),
        "dst_host_srv_rerror_rate": round(random.uniform(0, 0.1), 2),
        "_source_ip": random.choice(SOURCE_IPS),
        "_dest_ip": random.choice(DEST_IPS),
    }


def generate_attack_traffic() -> dict:
    """Generate an attack traffic sample with anomalous patterns."""
    attack_style = random.choice(["dos", "probe", "r2l", "u2r"])
    base = generate_normal_traffic()

    if attack_style == "dos":
        base.update({
            "duration": 0, "src_bytes": random.randint(0, 100),
            "dst_bytes": 0, "count": random.randint(200, 511),
            "srv_count": random.randint(1, 10),
            "serror_rate": round(random.uniform(0.8, 1.0), 2),
            "srv_serror_rate": round(random.uniform(0.8, 1.0), 2),
            "same_srv_rate": round(random.uniform(0, 0.2), 2),
            "diff_srv_rate": round(random.uniform(0.5, 1.0), 2),
            "flag": random.choice(["S0", "REJ"]),
            "_source_ip": random.choice(MALICIOUS_IPS),
        })
    elif attack_style == "probe":
        base.update({
            "duration": 0, "src_bytes": 0, "dst_bytes": 0,
            "count": random.randint(100, 511),
            "srv_count": random.randint(1, 5),
            "rerror_rate": round(random.uniform(0.5, 1.0), 2),
            "same_srv_rate": round(random.uniform(0, 0.3), 2),
            "diff_srv_rate": round(random.uniform(0.6, 1.0), 2),
            "dst_host_same_srv_rate": round(random.uniform(0, 0.2), 2),
            "flag": random.choice(["REJ", "RSTR", "S0"]),
            "service": random.choice(["private", "other"]),
            "_source_ip": random.choice(MALICIOUS_IPS),
        })
    elif attack_style == "r2l":
        base.update({
            "num_failed_logins": random.randint(3, 10),
            "logged_in": 0, "hot": random.randint(5, 20),
            "num_compromised": random.randint(0, 5),
            "flag": random.choice(["SF", "S0", "REJ"]),
            "service": random.choice(["ftp", "telnet", "ssh"]),
            "_source_ip": random.choice(MALICIOUS_IPS),
        })
    elif attack_style == "u2r":
        base.update({
            "root_shell": 1, "su_attempted": random.randint(1, 3),
            "num_root": random.randint(1, 10),
            "num_file_creations": random.randint(1, 20),
            "num_shells": random.randint(1, 5),
            "logged_in": 1,
            "_source_ip": random.choice(SOURCE_IPS),
        })

    return base


def generate_traffic_sample() -> dict:
    """Generate a single traffic sample (normal or attack based on ratio)."""
    if random.random() < settings.ATTACK_RATIO:
        sample = generate_attack_traffic()
    else:
        sample = generate_normal_traffic()

    source_ip = sample.pop("_source_ip", "192.168.1.1")
    dest_ip = sample.pop("_dest_ip", "172.16.0.1")

    return {
        "features": sample,
        "source_ip": source_ip,
        "dest_ip": dest_ip,
        "protocol": sample.get("protocol_type", "tcp"),
    }

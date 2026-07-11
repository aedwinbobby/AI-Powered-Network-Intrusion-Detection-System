"""
Constants used across the NIDS application.
Includes attack type definitions, severity levels, MITRE ATT&CK mappings,
and NSL-KDD dataset column definitions.
"""

# =============================================================================
# NSL-KDD Dataset Column Names (41 features + label + difficulty)
# =============================================================================
NSL_KDD_COLUMNS = [
    "duration", "protocol_type", "service", "flag", "src_bytes", "dst_bytes",
    "land", "wrong_fragment", "urgent", "hot", "num_failed_logins", "logged_in",
    "num_compromised", "root_shell", "su_attempted", "num_root",
    "num_file_creations", "num_shells", "num_access_files", "num_outbound_cmds",
    "is_host_login", "is_guest_login", "count", "srv_count", "serror_rate",
    "srv_serror_rate", "rerror_rate", "srv_rerror_rate", "same_srv_rate",
    "diff_srv_rate", "srv_diff_host_rate", "dst_host_count", "dst_host_srv_count",
    "dst_host_same_srv_rate", "dst_host_diff_srv_rate",
    "dst_host_same_src_port_rate", "dst_host_srv_diff_host_rate",
    "dst_host_serror_rate", "dst_host_srv_serror_rate", "dst_host_rerror_rate",
    "dst_host_srv_rerror_rate", "label", "difficulty"
]

# Categorical features that need encoding
CATEGORICAL_FEATURES = ["protocol_type", "service", "flag"]

# =============================================================================
# NSL-KDD Attack Types → 5-Class Mapping
# =============================================================================
ATTACK_CATEGORY_MAP = {
    # Normal
    "normal": "Normal",
    # DoS attacks
    "back": "DoS", "land": "DoS", "neptune": "DoS", "pod": "DoS",
    "smurf": "DoS", "teardrop": "DoS", "mailbomb": "DoS", "apache2": "DoS",
    "processtable": "DoS", "udpstorm": "DoS",
    # Probe attacks
    "ipsweep": "Probe", "nmap": "Probe", "portsweep": "Probe",
    "satan": "Probe", "mscan": "Probe", "saint": "Probe",
    # R2L attacks
    "ftp_write": "R2L", "guess_passwd": "R2L", "imap": "R2L",
    "multihop": "R2L", "phf": "R2L", "spy": "R2L", "warezclient": "R2L",
    "warezmaster": "R2L", "snmpgetattack": "R2L", "named": "R2L",
    "xlock": "R2L", "xsnoop": "R2L", "sendmail": "R2L",
    "httptunnel": "R2L", "worm": "R2L", "snmpguess": "R2L",
    # U2R attacks
    "buffer_overflow": "U2R", "loadmodule": "U2R", "perl": "U2R",
    "rootkit": "U2R", "xterm": "U2R", "ps": "U2R",
    "sqlattack": "U2R",
}

# Map 5-class categories to user-friendly attack types
CATEGORY_TO_ATTACK_TYPES = {
    "Normal": ["Normal"],
    "DoS": ["DDoS", "DoS", "Botnet"],
    "Probe": ["Port Scan", "Infiltration"],
    "R2L": ["Brute Force", "SQL Injection", "XSS", "Web Attack"],
    "U2R": ["Malware", "Brute Force"],
}

# =============================================================================
# Severity Levels
# =============================================================================
SEVERITY_LEVELS = {
    "Normal": "info",
    "DoS": "critical",
    "Probe": "high",
    "R2L": "high",
    "U2R": "critical",
}

SEVERITY_ORDER = {"critical": 4, "high": 3, "medium": 2, "low": 1, "info": 0}

# =============================================================================
# MITRE ATT&CK Mappings
# =============================================================================
MITRE_ATTACK_MAP = {
    "DoS": {
        "technique_id": "T1498",
        "technique_name": "Network Denial of Service",
        "tactic": "Impact",
        "description": "Adversaries may perform Network Denial of Service (DoS) attacks to degrade or block the availability of targeted resources.",
        "mitigation": [
            "Implement rate limiting on network traffic",
            "Deploy DDoS mitigation services (e.g., Cloudflare, AWS Shield)",
            "Configure firewall rules to block suspicious traffic patterns",
            "Enable SYN flood protection on network devices",
            "Monitor bandwidth usage for anomalies",
        ],
        "url": "https://attack.mitre.org/techniques/T1498/",
    },
    "Probe": {
        "technique_id": "T1046",
        "technique_name": "Network Service Discovery",
        "tactic": "Discovery",
        "description": "Adversaries may attempt to get a listing of services running on remote hosts and local network infrastructure devices.",
        "mitigation": [
            "Segment networks to limit lateral movement",
            "Disable unnecessary services and ports",
            "Implement intrusion detection/prevention systems",
            "Use host-based firewalls to restrict access",
            "Monitor for unusual port scanning activity",
        ],
        "url": "https://attack.mitre.org/techniques/T1046/",
    },
    "R2L": {
        "technique_id": "T1110",
        "technique_name": "Brute Force",
        "tactic": "Credential Access",
        "description": "Adversaries may use brute force techniques to gain access to accounts when passwords are unknown or when password hashes are obtained.",
        "mitigation": [
            "Enforce strong password policies",
            "Implement multi-factor authentication (MFA)",
            "Set account lockout policies after failed attempts",
            "Monitor authentication logs for anomalies",
            "Use CAPTCHA on login pages",
        ],
        "url": "https://attack.mitre.org/techniques/T1110/",
    },
    "U2R": {
        "technique_id": "T1068",
        "technique_name": "Exploitation for Privilege Escalation",
        "tactic": "Privilege Escalation",
        "description": "Adversaries may exploit software vulnerabilities in an attempt to elevate privileges.",
        "mitigation": [
            "Keep all systems and software up to date",
            "Implement least privilege access controls",
            "Use application whitelisting",
            "Deploy endpoint detection and response (EDR)",
            "Conduct regular vulnerability assessments",
        ],
        "url": "https://attack.mitre.org/techniques/T1068/",
    },
    "Normal": {
        "technique_id": "N/A",
        "technique_name": "No Threat Detected",
        "tactic": "N/A",
        "description": "Traffic appears to be normal network activity with no indicators of compromise.",
        "mitigation": ["Continue monitoring for anomalies"],
        "url": "",
    },
}

# =============================================================================
# Attack Type Display Names & Descriptions
# =============================================================================
ATTACK_TYPE_INFO = {
    "DDoS": {
        "icon": "🌊",
        "color": "#ef4444",
        "description": "Distributed Denial of Service — Overwhelms target with traffic from multiple sources",
    },
    "DoS": {
        "icon": "⚡",
        "color": "#f97316",
        "description": "Denial of Service — Disrupts service availability",
    },
    "Port Scan": {
        "icon": "🔍",
        "color": "#eab308",
        "description": "Network reconnaissance to discover open ports and services",
    },
    "Brute Force": {
        "icon": "🔐",
        "color": "#f59e0b",
        "description": "Systematic password guessing to gain unauthorized access",
    },
    "Botnet": {
        "icon": "🤖",
        "color": "#dc2626",
        "description": "Network of compromised devices controlled by an attacker",
    },
    "SQL Injection": {
        "icon": "💉",
        "color": "#b91c1c",
        "description": "Injection of malicious SQL code to manipulate databases",
    },
    "XSS": {
        "icon": "📜",
        "color": "#d97706",
        "description": "Cross-Site Scripting — Injection of malicious scripts into web pages",
    },
    "Malware": {
        "icon": "🦠",
        "color": "#9333ea",
        "description": "Malicious software designed to damage or exploit systems",
    },
    "Infiltration": {
        "icon": "🕵️",
        "color": "#7c3aed",
        "description": "Unauthorized access to network or system resources",
    },
    "Web Attack": {
        "icon": "🌐",
        "color": "#e11d48",
        "description": "Various attacks targeting web applications and servers",
    },
    "Normal": {
        "icon": "✅",
        "color": "#22c55e",
        "description": "Normal network traffic — no threat detected",
    },
}

# =============================================================================
# User Roles
# =============================================================================
ROLES = ["admin", "analyst", "viewer"]

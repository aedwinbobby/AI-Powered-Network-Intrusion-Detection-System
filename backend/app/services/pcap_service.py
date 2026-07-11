"""
PCAP Service: parses uploaded PCAP files and extracts features for prediction.
Uses dpkt as the primary parser (lightweight), with Scapy as optional fallback.
"""

import io
from typing import Optional

from backend.app.utils.logger import get_logger

logger = get_logger(__name__)


def parse_pcap(file_content: bytes) -> list[dict]:
    """Parse a PCAP file and extract network features for each packet."""
    try:
        return _parse_with_dpkt(file_content)
    except Exception as e:
        logger.warning(f"dpkt parsing failed: {e}. Trying scapy fallback...")
        try:
            return _parse_with_scapy(file_content)
        except ImportError:
            logger.error("Neither dpkt nor scapy could parse the file")
            return []
        except Exception as e2:
            logger.error(f"Scapy parsing also failed: {e2}")
            return []


def _parse_with_dpkt(file_content: bytes) -> list[dict]:
    """Parse PCAP using dpkt library."""
    import dpkt

    packets = []
    pcap = dpkt.pcap.Reader(io.BytesIO(file_content))

    for timestamp, buf in pcap:
        try:
            eth = dpkt.ethernet.Ethernet(buf)
            if not isinstance(eth.data, dpkt.ip.IP):
                continue
            ip = eth.data
            src_ip = _inet_ntoa(ip.src)
            dst_ip = _inet_ntoa(ip.dst)
            protocol = "tcp" if isinstance(ip.data, dpkt.tcp.TCP) else "udp" if isinstance(ip.data, dpkt.udp.UDP) else "icmp"
            src_port = getattr(ip.data, 'sport', 0)
            dst_port = getattr(ip.data, 'dport', 0)

            feature = _build_basic_features(
                protocol=protocol, src_bytes=len(buf), dst_bytes=0,
                src_ip=src_ip, dst_ip=dst_ip,
                src_port=src_port, dst_port=dst_port,
            )
            packets.append(feature)
        except Exception:
            continue

    logger.info(f"Parsed {len(packets)} packets from PCAP (dpkt)")
    return packets


def _parse_with_scapy(file_content: bytes) -> list[dict]:
    """Parse PCAP using Scapy library (optional fallback)."""
    import os
    import tempfile

    from scapy.all import IP, TCP, UDP, rdpcap

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pcap") as f:
        f.write(file_content)
        tmp_path = f.name

    try:
        pkts = rdpcap(tmp_path)
        packets = []
        for pkt in pkts:
            if IP in pkt:
                proto = "tcp" if TCP in pkt else "udp" if UDP in pkt else "icmp"
                feature = _build_basic_features(
                    protocol=proto, src_bytes=len(pkt), dst_bytes=0,
                    src_ip=pkt[IP].src, dst_ip=pkt[IP].dst,
                    src_port=pkt.sport if hasattr(pkt, 'sport') else 0,
                    dst_port=pkt.dport if hasattr(pkt, 'dport') else 0,
                )
                packets.append(feature)
        logger.info(f"Parsed {len(packets)} packets from PCAP (scapy)")
        return packets
    finally:
        os.unlink(tmp_path)


def _build_basic_features(protocol, src_bytes, dst_bytes, src_ip, dst_ip, src_port=0, dst_port=0) -> dict:
    """Build a feature dictionary from basic packet info."""
    service_map = {80: "http", 443: "http", 22: "ssh", 21: "ftp", 25: "smtp", 53: "dns", 23: "telnet"}
    service = service_map.get(dst_port, "other")

    return {
        "features": {
            "duration": 0, "protocol_type": protocol, "service": service,
            "flag": "SF", "src_bytes": src_bytes, "dst_bytes": dst_bytes,
            "land": 0, "wrong_fragment": 0, "urgent": 0, "hot": 0,
            "num_failed_logins": 0, "logged_in": 0, "num_compromised": 0,
            "root_shell": 0, "su_attempted": 0, "num_root": 0,
            "num_file_creations": 0, "num_shells": 0, "num_access_files": 0,
            "num_outbound_cmds": 0, "is_host_login": 0, "is_guest_login": 0,
            "count": 1, "srv_count": 1,
            "serror_rate": 0, "srv_serror_rate": 0, "rerror_rate": 0,
            "srv_rerror_rate": 0, "same_srv_rate": 1, "diff_srv_rate": 0,
            "srv_diff_host_rate": 0, "dst_host_count": 1, "dst_host_srv_count": 1,
            "dst_host_same_srv_rate": 1, "dst_host_diff_srv_rate": 0,
            "dst_host_same_src_port_rate": 0, "dst_host_srv_diff_host_rate": 0,
            "dst_host_serror_rate": 0, "dst_host_srv_serror_rate": 0,
            "dst_host_rerror_rate": 0, "dst_host_srv_rerror_rate": 0,
        },
        "source_ip": src_ip, "dest_ip": dst_ip,
        "source_port": src_port, "dest_port": dst_port,
        "protocol": protocol,
    }


def _inet_ntoa(addr: bytes) -> str:
    """Convert binary IP to string."""
    import socket
    return socket.inet_ntoa(addr)

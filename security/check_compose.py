"""Read JSON emitted by docker compose config --format json from stdin."""
import json
import sys


def check(services):
    errors = []
    for name in ("proxy", "site", "site-b"):
        if name not in services:
            errors.append(f"Missing service: {name}")
    for name, service in services.items():
        ports = service.get("ports", [])
        if name == "proxy":
            if len(ports) != 1 or not (
                ports[0].get("host_ip") == "127.0.0.1"
                and str(ports[0].get("published")) == "8080"
                and str(ports[0].get("target")) == "80"
                and ports[0].get("protocol", "tcp") == "tcp"
            ):
                errors.append("proxy must publish only 127.0.0.1:8080 -> 80/tcp")
        elif ports:
            errors.append(f"{name} must not publish host ports")
        if service.get("network_mode") == "host":
            errors.append(f"{name} must not use host networking")
        for mount in service.get("volumes", []):
            if mount["type"] == "bind" and not mount.get("read_only", False):
                errors.append(f"{name}: writable bind mount at {mount['target']}")
    return errors


if __name__ == "__main__":
    problems = check(json.load(sys.stdin)["services"])
    if problems:
        sys.exit("\n".join(problems))
    print("PASS: loopback proxy port, internal backends and read-only bind mounts")

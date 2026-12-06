#!/usr/bin/env python3
import hashlib
import ipaddress
from pathlib import Path
import re
from urllib.parse import urlparse

psl_path = Path("publicsuffix/public_suffix_list.dat")
url_column_header = "DOH URL"
doh_path = Path("curl.wiki/DNS-over-HTTPS.md")

def to_ascii(rule):
    return ".".join(
        label if label == "*" or label.isascii() else label.encode("idna").decode("ascii")
        for label in rule.split(".")
    )

def load_psl(path):
    rules, exceptions = set(), set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line == "// ===END ICANN DOMAINS===":
            break
        if not line or line.startswith("//"):
            continue
        rule = line.split()[0].lower()
        try:
            if rule.startswith("!"):
                exceptions.add(to_ascii(rule[1:]))
            else:
                rules.add(to_ascii(rule))
        except UnicodeError:
            pass
    return rules, exceptions

def suffix_labels(host, rules, exceptions):
    labels = host.split(".")
    for i in range(len(labels)):
        candidate = ".".join(labels[i:])
        if candidate in exceptions:
            return len(labels) - i - 1
        wildcard = ".".join(["*"] + labels[i + 1:])
        if candidate in rules or wildcard in rules:
            return len(labels) - i
    return 1

def cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]

def is_separator(line, width):
    parts = cells(line)
    return len(parts) == width and all(
        re.fullmatch(r":?-+:?", part) for part in parts
    )

def extract_domains(cell):
    result = []
    for url in re.findall(r'https?://[^\s<>\[\]()`"\']+', cell):
        host = urlparse(url).hostname
        if host:
            result.append(host)
    return result

def is_ip(host):
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False

def sha256sum(file):
    with open(file, 'rb', buffering=0) as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    domains = []
    lines = doh_path.read_text(encoding="utf-8").splitlines()
    for i in range(len(lines) - 1):
        headers = cells(lines[i])
        if url_column_header not in headers or not is_separator(lines[i + 1], len(headers)):
            continue
        column = headers.index(url_column_header)
        for line in lines[i + 2:]:
            if not line.strip() or "|" not in line:
                break
            row = cells(line)
            if column < len(row):
                domains.extend(extract_domains(row[column]))
    unique_domains = [d for d in dict.fromkeys(domains) if not is_ip(d)]
    if not unique_domains:
        raise SystemExit("No DoH domains found; wiki format may have changed")
    rules, exceptions = load_psl(psl_path)
    problem_domains = [
        d for d in unique_domains
        if len(d.split(".")) == suffix_labels(d, rules, exceptions) + 1
    ]
    problem_header = "\n".join(f"#   {d}" for d in problem_domains) or "#   (none)"
    file_out = f"""#{sha256sum(doh_path)}
#{sha256sum(psl_path)}
#
# DNS-over-HTTPS Providers
# Compiled from curl/curl wiki
# Problem domains identified using the Public Suffix List
#
# POTENTIAL PROBLEM DOMAINS:
#   !!! These DoH resolvers are at the root of their domain, so blocking
#   !!! these providers may block regular web access to these services.
{problem_header}
#
{"\n".join(unique_domains)}
"""
    Path("doh-list.txt").write_text(file_out, encoding="utf-8")

if __name__ == "__main__":
    main()
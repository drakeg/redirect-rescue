"""Conservative, approved-only exact-path redirect exports.

Configuration exports support a deliberately restricted ASCII URL subset.
Source queries and encoded source paths are rejected until server-specific
request normalization can be tested. All redirects discard incoming queries.
"""
import csv
import io
import re
from dataclasses import dataclass
from urllib.parse import urlsplit

@dataclass(frozen=True)
class Mapping:
    source: str
    destination: str
    approved: bool = False

PATH = re.compile(r"/[A-Za-z0-9_./~-]*")
TARGET = re.compile(r"https?://[A-Za-z0-9.-]+(?::(?:80|443))?/[A-Za-z0-9_./~%-]*")

def safe_path(path):
    return (bool(PATH.fullmatch(path)) and '//' not in path
            and not any(part in ('.', '..') for part in path.split('/')))

def approved_mappings(mappings, inventory, source_hosts):
    allowed = {d.url for d in inventory}
    result = {}
    for m in mappings:
        if m.approved is not True:
            continue
        if not safe_path(m.source):
            raise ValueError('Unsupported source path for exact configuration export')
        if m.destination not in allowed or not TARGET.fullmatch(m.destination):
            raise ValueError('Destination is unauthorized or unsupported for safe export')
        p = urlsplit(m.destination)
        if '%' in p.path or not safe_path(p.path):
            raise ValueError('Unsupported destination path normalization')
        if m.source in result and result[m.source] != m.destination:
            raise ValueError('Conflicting approved destinations')
        result[m.source] = m.destination
    # Reject all chains including loops within explicitly configured source hosts.
    for source, dest in result.items():
        p = urlsplit(dest)
        if p.hostname in source_hosts and p.path in result:
            raise ValueError('Redirect loop or chain within approved mappings')
    return sorted(result.items())

def export(mappings, inventory, source_hosts, fmt):
    rows = approved_mappings(mappings, inventory, source_hosts)
    if fmt == 'csv':
        out = io.StringIO(newline='')
        writer = csv.writer(out)
        writer.writerow(('source','destination','status'))
        writer.writerows((s,d,301) for s,d in rows)
        return out.getvalue()
    if fmt == 'apache':
        # Server/vhost context only, not .htaccess; QSD drops original query.
        return 'RewriteEngine On\n' + ''.join(
            f'RewriteRule ^{re.escape(s)}$ {d} [R=301,L,QSD,NE]\n' for s,d in rows)
    if fmt == 'nginx':
        return ''.join(f'location = {s} {{ return 301 {d}; }}\n' for s,d in rows)
    raise ValueError('Unsupported export format')

"""Offline, privacy-minimizing combined access log analysis."""
import re
from datetime import datetime
from collections import defaultdict
from urllib.parse import urlsplit
from dataclasses import dataclass

LINE = re.compile(r'^\S+ \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) HTTP/[\d.]+" (\d{3}) (?:\d+|-) "(?:[^"\\]|\\.)*" "((?:[^"\\]|\\.)*)"$')
BOT = re.compile(r'bot|crawler|spider|slurp', re.I)

def path_only(target):
    if not target.startswith('/') or target.startswith('//') or '\\' in target or any(ord(c)<32 or ord(c)==127 for c in target):
        raise ValueError('Invalid origin-form path')
    return target.split('?',1)[0].split('#',1)[0]

def analyze(lines, *, max_bytes=10_000_000, max_records=100_000, bot_pattern=BOT):
    counts = defaultdict(lambda: {'requests':0,'bot_requests':0,'first':None,'last':None,'statuses':{}})
    total=malformed=size=0
    for n,line in enumerate(lines,1):
        size += len(line.encode('utf-8'))
        if size>max_bytes or n>max_records: raise ValueError('Processing limit exceeded')
        m=LINE.fullmatch(line.rstrip('\r\n'))
        if not m: malformed+=1; continue
        stamp,method,target,status,agent=m.groups()
        try:
            ts=datetime.strptime(stamp,'%d/%b/%Y:%H:%M:%S %z')
            path=path_only(target)
            code=int(status)
            if not 100<=code<=599: raise ValueError('status')
        except ValueError: malformed+=1; continue
        total+=1
        if code not in (404,410): continue
        row=counts[path]; row['requests']+=1; row['bot_requests']+=bool(bot_pattern.search(agent)); row['statuses'][code]=row['statuses'].get(code,0)+1
        row['first']=min(row['first'] or ts,ts); row['last']=max(row['last'] or ts,ts)
    return {'observed_requests':total,'malformed_records':malformed,'broken':dict(counts)}

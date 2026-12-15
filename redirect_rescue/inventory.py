"""Bounded offline inventory import and explainable destination ranking."""
import csv
import io
import re
from urllib.parse import urlsplit
from dataclasses import dataclass
from defusedxml import ElementTree
from rapidfuzz import fuzz

@dataclass(frozen=True)
class Destination:
    url: str
    title: str = ''
    category: str = ''

def validate_url(url, hosts):
    if not url or len(url)>4096 or any(ord(c)<33 or ord(c)==127 for c in url) or '\\' in url:
        raise ValueError('Invalid URL')
    p=urlsplit(url)
    if p.scheme not in ('http','https') or p.hostname not in hosts or p.username is not None or p.password is not None or p.fragment or p.port not in (None,80,443):
        raise ValueError('URL outside authorized inventory')
    if p.path.startswith('//') or re.search(r'%(?![0-9a-fA-F]{2})',url):
        raise ValueError('Invalid URL path or encoding')
    return url

def import_inventory(data, fmt, hosts, *, max_bytes=5_000_000, max_rows=20000):
    if len(data)>max_bytes: raise ValueError('Inventory too large')
    if fmt=='csv':
        reader=csv.DictReader(io.StringIO(data.decode('utf-8-sig')))
        if not reader.fieldnames or 'url' not in reader.fieldnames: raise ValueError('Missing url column')
        rows=((r.get('url'),r.get('title') or '',r.get('category') or '') for r in reader)
    elif fmt=='xml':
        root=ElementTree.fromstring(data)
        if root.tag not in ('urlset','{http://www.sitemaps.org/schemas/sitemap/0.9}urlset'): raise ValueError('Expected sitemap urlset')
        ns=root.tag[:-6]
        rows=((n.findtext(ns+'loc'),'', '') for n in root.findall(ns+'url'))
    else: raise ValueError('Unsupported inventory format')
    result={}
    for i,(url,title,category) in enumerate(rows,1):
        if i>max_rows: raise ValueError('Too many inventory rows')
        url=validate_url(url,hosts)
        result.setdefault(url,Destination(url,title[:500],category[:200]))
    return list(result.values())

def rank(source, inventory, *, limit=5, threshold=35):
    if not 1<=limit<=20 or not 0<=threshold<=100: raise ValueError('Invalid ranking options')
    if not source.startswith('/') or source.startswith('//'): raise ValueError('Expected source path')
    old=urlsplit(source).path
    if old=='/': return []
    a=set(filter(None,old.lower().split('/')))
    ids=set(re.findall(r'\d{3,}',old))
    candidates=[]
    for d in inventory:
        p=urlsplit(d.url)
        path=p.path or '/'
        if path=='/': continue
        b=set(filter(None,path.lower().split('/')))
        overlap=100*len(a&b)/max(1,len(a|b))
        similarity=fuzz.ratio(old.lower(),path.lower())
        leaf=fuzz.ratio(old.rstrip('/').split('/')[-1].lower(),path.rstrip('/').split('/')[-1].lower())
        shared_ids=ids & set(re.findall(r'\d{3,}',path))
        score=min(100,round(.45*similarity+.35*leaf+.20*overlap+(15 if shared_ids else 0)))
        if score>=threshold:
            reasons=[f'Path similarity {similarity:.0f}%',f'Final component similarity {leaf:.0f}%',f'Shared path components {len(a&b)}']
            if shared_ids: reasons.append('Shared numeric identifier')
            candidates.append({'url':d.url,'score':score,'reasons':reasons})
    return sorted(candidates,key=lambda c:(-c['score'],c['url']))[:limit]

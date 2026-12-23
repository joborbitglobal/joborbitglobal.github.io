#!/usr/bin/env python3
"""Fetch public Google News RSS job-search feeds and publish a review-first jobs.json."""
import json, re, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path

FEEDS = {
    'Pakistan': ['Pakistan jobs hiring vacancy government private careers'],
    'UAE': ['UAE jobs hiring vacancy careers visa sponsorship'],
    'Saudi Arabia': ['Saudi Arabia jobs hiring vacancy careers'],
    'Qatar': ['Qatar jobs hiring vacancy careers'],
    'Europe': ['Europe jobs visa sponsorship hiring careers'],
    'United Kingdom': ['UK jobs visa sponsorship hiring careers'],
}

def clean(s):
    return re.sub(r'\s+', ' ', unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()

def main():
    jobs=[]; seen=set()
    for country, terms in FEEDS.items():
        for term in terms:
            q=f'{term} when:7d'
            url='https://news.google.com/rss/search?q='+urllib.parse.quote(q)+'&hl=en&gl=US&ceid=US:en'
            req=urllib.request.Request(url,headers={'User-Agent':'JobOrbitPublicFeed/1.0 (+https://github.com/) '})
            try:
                with urllib.request.urlopen(req,timeout=25) as response: data=response.read()
                root=ET.fromstring(data)
            except Exception as exc:
                print(f'Feed failed for {country}: {exc}'); continue
            for item in root.findall('.//item'):
                title=clean(item.findtext('title'))
                link=(item.findtext('link') or '').strip()
                desc=clean(item.findtext('description'))[:420]
                pub=item.findtext('pubDate') or ''
                if not title or not link or link in seen: continue
                seen.add(link)
                publisher=''
                source=item.find('source')
                if source is not None: publisher=clean(source.text)
                # Basic sector classification is only a convenience, not a verified label.
                sector='Government' if re.search(r'government|civil service|public sector|ministry|municipal', title+' '+desc, re.I) else 'Private'
                published=pub
                try: published=parsedate_to_datetime(pub).astimezone(timezone.utc).strftime('%Y-%m-%d')
                except Exception: pass
                jobs.append({'title':title[:180], 'employer':publisher or 'Publisher shown in original article', 'country':country, 'sector':sector, 'published':published, 'url':link, 'desc':desc or 'Open the original publisher page to review the vacancy, employer and application instructions.', 'source':'Google News RSS discovery feed'})
            time.sleep(0.4)
    out={'updated_utc':datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M'), 'jobs':jobs}
    Path('jobs.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Wrote {len(jobs)} discovered listings.')
if __name__=='__main__': main()

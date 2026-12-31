#!/usr/bin/env python3
"""ghlink.py OWNER/REPO RUN ARTIFACT : a link to the artifact that a web page may read, good for 10 minutes. Needs gh signed in."""
import json, subprocess, sys, urllib.request
repo, run, name = sys.argv[1:4]
r = subprocess.run(["gh", "api", f"repos/{repo}/actions/runs/{run}/artifacts?name={name}"], capture_output=True, text=True)
a = [x for x in json.loads(r.stdout or "{}").get("artifacts", []) if not x["expired"]]
if not a:
    sys.exit("no such artifact, or it has expired: " + (r.stderr or name))
class Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *k): return None
token = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
q = urllib.request.Request(a[-1]["archive_download_url"], headers={"Authorization": "Bearer " + token})
try:
    urllib.request.build_opener(Stay).open(q); sys.exit("GitHub gave no link")
except urllib.error.HTTPError as e:
    if e.code not in (302, 307): sys.exit(f"GitHub says {e.code}")
    link = e.headers["Location"]
n = urllib.request.urlopen(urllib.request.Request(link, headers={"Range": "bytes=0-0"})).headers["Content-Range"].split("/")[1]
print(link + "&x-size=" + n)

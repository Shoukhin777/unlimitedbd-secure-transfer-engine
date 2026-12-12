# Created and owned by Shoukhin.
import json,re
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import http.client,ssl,time,hashlib,tempfile,os
MAX=64*1024*1024
def parse_url(s):
    if not isinstance(s,str) or not 1<=len(s)<=2000 or not s.isascii() or any(ord(c)<=32 or ord(c)==127 for c in s) or "\\" in s:raise ValueError("invalid URL")
    p=urlsplit(s)
    if p.scheme!="https" or not p.hostname or p.username is not None or p.password is not None or p.query or p.fragment or not p.path.startswith("/") or p.path.startswith("//"):raise ValueError("trusted HTTPS resource required")
    port=p.port if p.port is not None else 443
    return p.hostname,num(port,1,65535),p.path
def plan(d):
    host,port,path=parse_url(d["url"]);n=num(d["expected_bytes"],1,MAX);workers=num(d["workers"],1,4);digest=d["sha256"]
    if not isinstance(digest,str) or not re.fullmatch(r"[a-f0-9]{64}",digest):raise ValueError("expected SHA256 required")
    workers=min(workers,n);ranges=[(i*n//workers,(i+1)*n//workers-1) for i in range(workers)]
    return (host,port,path),n,digest,ranges
def run(d):
    endpoint,n,digest,ranges=plan(d)
    return {"executed":False,"expected_bytes":n,"expected_sha256":digest,"ranges":[{"start":a,"end":b} for a,b in ranges]}
def fetch_range(endpoint,total,start,end,context):
    host,port,path=endpoint;need=end-start+1;deadline=time.monotonic()+30
    conn=http.client.HTTPSConnection(host,port,context=context,timeout=5)
    try:
        conn.request("GET",path,headers={"Range":f"bytes={start}-{end}","Accept-Encoding":"identity","Connection":"close"})
        r=conn.getresponse()
        if r.status!=206 or r.getheader("Content-Range")!=f"bytes {start}-{end}/{total}" or r.getheader("Content-Length")!=str(need) or r.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError("unexpected range response")
        chunks=[];size=0
        while size<need:
            if time.monotonic()>deadline:raise TimeoutError("range deadline")
            b=r.read1(min(65536,need-size))
            if not b:raise ValueError("incomplete range")
            chunks.append(b);size+=len(b)
        return b"".join(chunks)
    finally:conn.close()
def download(d,output,cafile=None,fetch=fetch_range):
    endpoint,n,digest,ranges=plan(d);out=Path(output)
    if out.exists() or out.is_symlink():raise ValueError("destination exists")
    parent=out.parent.resolve(strict=True)
    if not parent.is_dir():raise ValueError("invalid output directory")
    context=ssl.create_default_context(cafile=cafile)
    with ThreadPoolExecutor(max_workers=len(ranges)) as pool:
        tasks=[pool.submit(fetch,endpoint,n,a,b,context) for a,b in ranges]
        chunks=[f.result() for f in tasks]
    h=hashlib.sha256()
    for (a,b),chunk in zip(ranges,chunks):
        if not isinstance(chunk,bytes) or len(chunk)!=b-a+1:raise ValueError("incorrect range length")
        h.update(chunk)
    if h.hexdigest()!=digest:raise ValueError("digest mismatch")
    with tempfile.TemporaryDirectory(prefix=".verified-transfer-",dir=parent) as td:
        p=Path(td)/"verified.bin"
        with p.open("xb") as f:
            for chunk in chunks:f.write(chunk)
            f.flush();os.fsync(f.fileno())
        os.link(p,parent/out.name)
    return {"executed":True,"bytes":n,"sha256":digest,"verified":True}

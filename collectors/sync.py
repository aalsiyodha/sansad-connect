"""Consume a single immutable Sansad Data revision. No writes until validation."""
import csv,datetime,hashlib,io,json,os,pathlib,re,tempfile,time,urllib.request,urllib.error
ROOT=pathlib.Path(__file__).resolve().parents[1]
REPO="aalsiyodha/sansad-data"
def fetch(url,limit=5_000_000):
    for attempt in range(3):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"SansadConnect/0.2"})
            with urllib.request.urlopen(req,timeout=45) as r: raw=r.read(limit+1)
            if len(raw)>limit: raise ValueError("Download too large")
            return raw
        except urllib.error.HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==2: raise
            time.sleep(2**attempt)
        except (urllib.error.URLError,TimeoutError):
            if attempt==2: raise
            time.sleep(2**attempt)
def checked(base,catalog,id,loader):
    entries=[e for e in catalog["datasets"] if e["id"]==id]
    if len(entries)!=1: raise ValueError("Missing or duplicate catalogue entry")
    e=entries[0]; path=e["path"]
    if e["status"]!="published_snapshot" or not re.fullmatch(r"data/[a-zA-Z0-9_./-]+",path) or ".." in path.split("/"): raise ValueError("Unsafe/unavailable entry")
    if not 0<e["bytes"]<=5_000_000: raise ValueError("Invalid asset size")
    raw=loader(base+path)
    if len(raw)!=e["bytes"] or hashlib.sha256(raw).hexdigest()!=e["sha256"]: raise ValueError("Asset checksum mismatch")
    return raw,e
def collect(loader=fetch):
    sha=json.loads(loader("https://api.github.com/repos/"+REPO+"/commits/main"))["sha"]
    if not re.fullmatch("[a-f0-9]{40}",sha): raise ValueError("Invalid revision")
    base="https://raw.githubusercontent.com/"+REPO+"/"+sha+"/"
    cat=json.loads(loader(base+"data/catalog.json"))
    raw,e=checked(base,cat,"members",loader)
    payload=json.loads(raw); rows=payload["members"]
    if len(rows)!=e["records"]: raise ValueError("Catalogue count mismatch")
    datetime.date.fromisoformat(payload["updated"])
    if not isinstance(payload["source"],str) or not payload["source"]: raise ValueError("Missing provenance")
    seen=set(); counts={"LS":0,"RS":0}; safe=[]
    for m in rows:
        house=m["house"]
        if house not in counts or not all(isinstance(m.get(k),str) and m[k].strip() for k in ("name","state","party")): raise ValueError("Invalid member")
        if m.get("source")!="https://sansad.in/"+house.lower()+"/members": raise ValueError("Invalid official directory")
        if m.get("emails"): raise ValueError("Unexpected contact data")
        seat=m.get("constituency","")
        if not isinstance(seat,str): raise ValueError("Invalid constituency")
        if house=="LS" and not seat.strip(): raise ValueError("Missing LS constituency")
        key=(m.get("official_namespace"),m["official_id"]) if m.get("official_id") else (house,m["state"].casefold(),m["name"].casefold(),seat.casefold())
        if key in seen: raise ValueError("Duplicate member")
        seen.add(key); counts[house]+=1
        safe.append({k:m[k] for k in ("name","house","state","party","source")} | {"constituency":seat,"emails":[]})
    if not 480<=counts["LS"]<=543 or not 210<=counts["RS"]<=245: raise ValueError("Coverage guard")
    quality=None
    if any(x["id"]=="quality" and x["status"]=="published_snapshot" for x in cat["datasets"]):
        quality=json.loads(checked(base,cat,"quality",loader)[0])
    result={"members":safe,"updated":payload["updated"],"complete":False,"source":payload["source"],"upstream_commit":sha,"upstream_sha256":e["sha256"],"membership_independently_verified":bool(quality and quality.get("membership_independently_verified") is True)}
    return result
def write(path,content):
    fd,tmp=tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8",newline="") as f:f.write(content)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def main():
    payload=collect()
    p=ROOT/"data";p.mkdir(exist_ok=True)
    buf=io.StringIO(newline="")
    w=csv.DictWriter(buf,fieldnames=["name","house","state","constituency","party","source"],extrasaction="ignore");w.writeheader();w.writerows(payload["members"])
    write(p/"members.json",json.dumps(payload,ensure_ascii=False,indent=2)+"\n")
    write(p/"members.csv",buf.getvalue())
    print("Validated",len(payload["members"]),"records from",payload["upstream_commit"])
if __name__=="__main__":main()

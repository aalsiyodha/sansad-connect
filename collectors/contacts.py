"""Read only contact emails displayed on public parliamentary directory pages.

No guessing, private profiles, CAPTCHA bypass, mail probing, or bulk sending.
Browser runs only during collection, not for visitors.
"""
import datetime,json,pathlib,re,unicodedata
from collections import defaultdict
from urllib.parse import urlparse
from collectors.sync import write
ROOT=pathlib.Path(__file__).resolve().parents[1]
EMAIL=re.compile(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
TITLES={"shri","smt","dr","adv","prof","kumari","km","thiru","shrimati","shree","mr","mrs","ms","hon"}
ALIASES={"keralam":"kerala","orissa":"odisha","nct of delhi":"delhi","national capital territory of delhi":"delhi","jammu kashmir":"jammu and kashmir","j k":"jammu and kashmir"}
def norm(s):
    return " ".join("".join(c if unicodedata.category(c)[0] in "LNM" else " " for c in unicodedata.normalize("NFKC",str(s or "")).lower()).split())
def key(m):return "|".join(norm(m.get(k)) for k in ("house","state","constituency","name"))
def name_key(s):return " ".join(sorted(x for x in norm(s).split() if x not in TITLES))
def state_key(s):
    n=norm(s);return ALIASES.get(n,n)
def match_key(h,n,s,c):return (h,name_key(n),state_key(s),norm(c) if h=="LS" else "")
def emails(text):
    t=re.sub(r"\s*\[at\]\s*","@",text,flags=re.I)
    t=re.sub(r"\s*\[dot\]\s*",".",t,flags=re.I)
    return sorted(set(v.lower() for v in EMAIL.findall(t)))
def table_records(matrix,house):
    if not matrix:return []
    headers=[norm(v) for v in matrix[0]]
    def col(options):
        return next((i for i,h in enumerate(headers) if h in options),None)
    ni=col({"name","member name","name of member","name of the member","mp name"})
    si=col({"state","state union territory","state ut","state name","state u t"})
    ci=col({"constituency","constituency name","parliamentary constituency"})
    ei=col({"email","email id","email ids","e mail","e mail id","email address","e mail address"})
    if ni is None or si is None or ei is None or (house=="LS" and ci is None):return []
    out=[]
    for row in matrix[1:]:
        if len(row)!=len(headers):continue
        addresses=emails(row[ei])
        if addresses:out.append((match_key(house,row[ni],row[si],row[ci] if ci is not None else ""),addresses))
    return out
def collect_public(page,house):
    url="https://sansad.in/"+house.lower()+"/members"
    page.goto(url,wait_until="domcontentloaded",timeout=60000)
    page.wait_for_timeout(5000)
    if urlparse(page.url).hostname!="sansad.in":raise ValueError("Unexpected directory redirect")
    # A public table with explicit email and identity columns is the only accepted source.
    # Select page size only when a native, visible size control exists.
    for select in page.locator("select").all():
        if not select.is_visible():continue
        opts=select.locator("option").all_text_contents()
        for size in ("500","200","100","50"):
            if size in [o.strip() for o in opts]:
                select.select_option(label=size);page.wait_for_timeout(2000);break
    collected={}
    for _ in range(70):
        matrices=page.locator("table:visible").evaluate_all("""tables=>tables.map(t=>Array.from(t.rows,r=>Array.from(r.cells,c=>c.innerText.trim())))""")
        rows=[v for matrix in matrices for v in table_records(matrix,house)]
        new=0
        for k,addresses in rows:
            if k not in collected:new+=1;collected[k]=set(addresses)
            else:collected[k].update(addresses)
        if not new:break
        candidates=page.locator('button[aria-label="Next page"]:visible, button[aria-label="Next Page"]:visible, button[title="Next Page"]:visible, button[title="Next page"]:visible')
        if candidates.count()!=1 or not candidates.first.is_enabled():break
        candidates.first.click();page.wait_for_timeout(1500)
    return collected
def reconcile(roster,public,day):
    index=defaultdict(list)
    for m in roster:index[match_key(m["house"],m["name"],m["state"],m.get("constituency",""))].append(m)
    records=[]
    for k,addresses in public.items():
        candidates=index.get(k,[])
        if len(candidates)!=1 or not addresses:continue
        m=candidates[0]
        records.append({"key":key(m),"emails":sorted(addresses),"source":"https://sansad.in/"+m["house"].lower()+"/members","retrieved_on":day})
    return sorted(records,key=lambda r:r["key"])
def main():
    from playwright.sync_api import sync_playwright
    p=ROOT/"data";snapshot=json.loads((p/"members.json").read_text())
    if not re.fullmatch("[a-f0-9]{40}",snapshot.get("upstream_commit","")):raise ValueError("Unpinned roster")
    public={}
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        page=browser.new_page()
        for house in ("LS","RS"):
            try:public.update(collect_public(page,house))
            except Exception as e:print(house,"public directory unavailable:",type(e).__name__)
        browser.close()
    records=reconcile(snapshot["members"],public,datetime.date.today().isoformat())
    print("Matched public contacts:",len(records),"of",len(snapshot["members"]))
    # Never replace a useful snapshot with an empty or severely reduced result.
    path=p/"contacts.json"
    previous=json.loads(path.read_text()) if path.exists() else {}
    if not records or len(records)<.9*len(previous.get("records",[])):raise ValueError("Insufficient public contact coverage; retaining last good snapshot")
    payload={"upstream_commit":snapshot["upstream_commit"],"records":records,"matched":len(records),"total":len(snapshot["members"]),"verification":"public listing only; mailbox activity not verified"}
    write(path,json.dumps(payload,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()

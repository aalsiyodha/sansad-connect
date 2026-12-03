import json,csv,urllib.request,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parents[1]
URL="https://raw.githubusercontent.com/aalsiyodha/sansad-data/main/data/members.json"
with urllib.request.urlopen(URL,timeout=45) as r:
    payload=json.loads(r.read(10_000_000))
rows=payload["members"]
for house,minimum,maximum in [("LS",480,543),("RS",210,245)]:
    group=[m for m in rows if m.get("house")==house]
    assert minimum<=len(group)<=maximum, f"Invalid {house} coverage"
    assert len({(m["name"].casefold(),m["state"].casefold()) for m in group})==len(group)
assert all(m.get("name") and m.get("party") and m.get("state") and m.get("house") in ("LS","RS") and m.get("source") in ("https://sansad.in/ls/members","https://sansad.in/rs/members") and not m.get("emails") for m in rows)
assert re.fullmatch(r"\d{4}-\d{2}-\d{2}",payload["updated"])
p=ROOT/"data"
(p/"members.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
fields=["name","house","state","constituency","party","source"]
with (p/"members.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(rows)

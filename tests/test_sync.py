import hashlib,json,unittest
from collectors.sync import collect
class SyncTests(unittest.TestCase):
    def fixture(self):
        rows=[dict(name="Member "+str(i),state="Delhi",party="P",house=h,constituency="Seat "+str(i) if h=="LS" else "",source="https://sansad.in/"+h.lower()+"/members",emails=[]) for h,n in (("LS",480),("RS",210)) for i in range(n)]
        raw=json.dumps(dict(members=rows,updated="2026-12-04",source="fixture")).encode()
        cat={"datasets":[dict(id="members",path="data/members.json",status="published_snapshot",bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),records=len(rows))]}
        return raw,cat
    def test_success(self):
        raw,cat=self.fixture()
        def load(url):return json.dumps({"sha":"a"*40}).encode() if url.endswith("commits/main") else json.dumps(cat).encode() if url.endswith("catalog.json") else raw
        self.assertEqual(len(collect(load)["members"]),690)
    def test_corruption(self):
        raw,cat=self.fixture()
        def load(url):return json.dumps({"sha":"a"*40}).encode() if url.endswith("commits/main") else json.dumps(cat).encode() if url.endswith("catalog.json") else raw+b" "
        with self.assertRaises(ValueError):collect(load)

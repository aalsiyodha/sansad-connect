import unittest
from collectors.contacts import table_records,reconcile,emails
class ContactTests(unittest.TestCase):
    def test_only_public_column(self):
        rows=[["Name","State/Union Territory","Constituency","Email ID","Other"],["Example, Shri A","Jammu and Kashmir","Example Seat","office[at]example[dot]org","other@example.org"]]
        k,addresses=table_records(rows,"LS")[0]
        self.assertEqual(addresses,["office@example.org"])
        roster=[dict(name="Shri A Example",house="LS",state="Jammu and Kashmir",constituency="Example Seat")]
        self.assertEqual(len(reconcile(roster,{k:addresses},"2026-12-04")),1)
        self.assertEqual(reconcile(roster+roster,{k:addresses},"2026-12-04"),[])
    def test_no_email_column(self):
        self.assertEqual(table_records([["Name","State","Constituency"],["Example","Delhi","Seat"]],"LS"),[])
    def test_deobfuscation(self):
        self.assertEqual(emails("office[at]example[dot]org"),["office@example.org"])

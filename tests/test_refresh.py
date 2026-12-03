import unittest
from collectors.refresh import parse
class TestParse(unittest.TestCase):
    def test_public_fields(self):
        rows=parse("name,state,party,constituency,email\nExample,Kerala,Example Party,Example Seat,x@example.org\n","LS")
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["emails"],[])
        self.assertEqual(rows[0]["state"],"Kerala")
    def test_former(self):
        self.assertEqual(parse("name,state,party,status\nExample,Delhi,Example Party,former\n","RS"),[])
    def test_missing(self):
        self.assertEqual(parse("name,state,party\nExample,,Example Party\n","LS"),[])
if __name__=="__main__": unittest.main()

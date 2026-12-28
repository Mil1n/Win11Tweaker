import unittest, io, types
from datetime import date
import stat
import win11_dashboard as w11

class Win11(unittest.TestCase):
    def test_changed_and_invalid(self):
        a={key:"missing" for key in w11.KEYS}
        b=dict(a,compact_view="on",case_converter="invalid")
        page=w11.render(a,b)
        self.assertEqual(page.count('class="changed"'),2)
        self.assertIn('href="data:image/svg+xml;base64,',page)
        self.assertIn('invalid',page)
        self.assertIn('neither checks',page)
    def test_missing_fields(self):
        with self.assertRaises(ValueError):
            w11.render({})

if __name__=='__main__':
    unittest.main()

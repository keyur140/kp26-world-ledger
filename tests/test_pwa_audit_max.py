# SPDX-License-Identifier: AGPL-3.0-only
import pathlib, re, unittest
R=pathlib.Path(__file__).resolve().parents[1]
class T(unittest.TestCase):
 def test_fixes(self):
  js=(R/'app/app.js').read_text(); css=(R/'app/styles.css').read_text(); html=(R/'index.html').read_text()
  for x in ['unknownEntity','Atlantis','of ${countries.length} countries','ledger records inside','unchecked RTL','earthSector','syncEarth']: self.assertIn(x,js)
  for x in ['data-theme="dark"] .hero','data-theme="dark"] .hero h1','data-theme="dark"] .hero .sub','data-theme="dark"] .hero .badge','white-space:nowrap','7.2rem','[dir="rtl"] main']: self.assertIn(x,css)
  self.assertIn('id="earthSector"',html); self.assertIn('id="earthCountry"',html)
  self.assertRegex((R/'sw.js').read_text(),r'kp26-world-ledger-\d{4}-\d{2}-v\d+')
if __name__=='__main__': unittest.main()

import json, tempfile, unittest
from pathlib import Path
from recovery_kit.core import validate, missing_paths, create_template, load, export_markdown

class RecoveryTests(unittest.TestCase):
    def test_schema_and_gaps(self):
        data={"version":1,"accounts":[{"label":"Synthetic email","mfa_configured":True,"recovery_email_configured":False,"recovery_phone_configured":True,"backup_location_hint":"fictional secure drawer"}]}
        self.assertEqual(validate(data),[])
        self.assertEqual(missing_paths(data),[("Synthetic email",["recovery email"])])
        bad=json.loads(json.dumps(data)); bad["accounts"][0]["recovery_code"]="never allowed"
        self.assertTrue(validate(bad))
    def test_files_and_redaction(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"check.json"; create_template(p); self.assertEqual(p.stat().st_mode&0o777,0o600); self.assertEqual(load(p),{"version":1,"accounts":[]})
            data={"version":1,"accounts":[{"label":"Synthetic","mfa_configured":True,"recovery_email_configured":True,"recovery_phone_configured":False,"backup_location_hint":"private drawer label"}]}
            out=Path(d)/"report.md"; export_markdown(data,out); text=out.read_text(); self.assertNotIn("private drawer label",text); self.assertIn("[redacted]",text); self.assertIn("recovery phone",text)
    def test_rejects_bad_status_types(self):
        data={"version":1,"accounts":[{"label":"x","mfa_configured":1,"recovery_email_configured":False,"recovery_phone_configured":False,"backup_location_hint":None}]}
        self.assertTrue(validate(data))

if __name__=="__main__": unittest.main()

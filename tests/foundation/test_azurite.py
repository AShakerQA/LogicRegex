import json
from pathlib import Path
import tempfile
import unittest

from scripts.azurite import APP, configure, storage


class AzuriteTests(unittest.TestCase):
    def test_local_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            template = "local.settings.example.json"
            (folder / template).write_bytes((APP / template).read_bytes())
            configure(folder, 11001)
            path = folder / "local.settings.json"
            settings = json.loads(path.read_text())
            value = settings["Values"]["AzureWebJobsStorage"]
            for service, port in (("Queue", 11001), ("Blob", 10000), ("Table", 10002)):
                self.assertIn(f"{service}Endpoint=http://127.0.0.1:{port}/devstoreaccount1;", value)
            self.assertNotIn(":10001/", value)
            settings["Values"]["Other"] = "preserved"
            path.write_text(json.dumps(settings))
            configure(folder, 11001)
            self.assertEqual(settings, json.loads(path.read_text()))

    def test_refuses_custom_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "local.settings.json"
            for item in ({"Values": {"AzureWebJobsStorage": "private"}},
                         {"IsEncrypted": True, "Values": {}},
                         {"Values": {"FUNCTIONS_WORKER_RUNTIME": "node"}}):
                original = json.dumps(item)
                path.write_text(original)
                with self.assertRaises(ValueError):
                    configure(path.parent, 11001)
                self.assertEqual(original, path.read_text())

    def test_refuses_invalid_ports(self):
        for port in (0, 7071, 10000, 10002, 65536):
            with self.assertRaises(ValueError):
                storage(port)

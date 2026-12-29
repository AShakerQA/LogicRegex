"""The designer probe must never ask for a callback or execute a workflow."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
import unittest
from unittest.mock import patch

from scripts import verify_host as host


class DesignerTests(unittest.TestCase):
    def run_probe(self, responses):
        with patch.object(host, "request", side_effect=responses) as request, redirect_stdout(io.StringIO()):
            try:
                host.main(["--designer-port", "8123"])
            finally:
                for call in request.call_args_list:
                    self.assertEqual(call.args[0], 8123)
                    self.assertTrue(call.args[1].startswith(host.BASE + "/operationGroups"))
                    self.assertIsNone(call.args[2] if len(call.args) > 2 else call.kwargs.get("body"))
            return request

    def test_get_only(self):
        fields = {"text": {"type": "string"}, "pattern": {"type": "string"}, "caseSensitive": {"type": "boolean"}}
        body = {"properties": {"isMatch": {"type": "boolean"}}}
        manifest = {"inputs": {"properties": fields}, "outputs": {"properties": {"body": body}}}
        action = {"name": "matchRegex", "properties": {"manifest": manifest}}
        calls = self.run_probe([(200, json.dumps([{"id": host.PROVIDER}])), (200, json.dumps(action))])
        self.assertEqual(calls.call_count, 2)
        self.assertIn("/logicRegex/operations/matchRegex?", calls.call_args.args[1])

    def test_missing_provider_vs_missing_operation(self):
        with self.assertRaisesRegex(SystemExit, "missing from the local provider catalog"):
            self.run_probe([(200, '[{"id":"/serviceProviders/example"}]')])
        catalog = (200, json.dumps([{"id": host.PROVIDER}]))
        with self.assertRaisesRegex(SystemExit, "Operation discovery returned HTTP 404"):
            self.run_probe([catalog, (404, "{}")])
        with self.assertRaisesRegex(SystemExit, "expanded manifest is missing"):
            self.run_probe([catalog, (200, '{"name":"matchRegex","properties":{}}')])

    def test_ambiguous_or_invalid_port_does_not_fall_back_to_runtime(self):
        with patch.object(host, "request") as request, redirect_stderr(io.StringIO()):
            for args in (["0"], ["65536"], ["8123", "--port", "7072"]):
                with self.assertRaises(SystemExit):
                    host.main(["--designer-port", *args])
            request.assert_not_called()

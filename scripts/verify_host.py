"""Probe an already running local Logic Apps Standard host with synthetic data."""

import argparse
from http.client import HTTPConnection, HTTPException
import json
import time
from urllib.parse import urlsplit

BASE = "/runtime/webhooks/workflow/api/management"
VERSION = "?api-version=2018-11-01"
PROVIDER = "/serviceProviders/logicRegex"
MAX_BYTES = 16 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def request(port, path, body=None, timeout=15):
    # Only the path varies. Never use proxy settings or follow redirects.
    connection = HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        if body is None:
            connection.request("GET", path)
        else:
            connection.request("POST", path, json.dumps(body), {"Content-Type": "application/json"})
        response = connection.getresponse()
        data = response.read(MAX_BYTES + 1)
        require(len(data) <= MAX_BYTES, "Host response exceeded the size limit.")
        return response.status, data
    finally:
        connection.close()


def collection(data):
    value = json.loads(data)
    if isinstance(value, dict):
        value = value["value"]
    require(isinstance(value, list) and all(isinstance(x, dict) for x in value),
            "Unexpected catalog response.")
    return value


def wait_for_catalog(port, wait):
    deadline = time.monotonic() + wait
    while (remaining := deadline - time.monotonic()) > 0:
        try:
            status, data = request(port, BASE + "/operationGroups" + VERSION, timeout=min(5, remaining))
            if status == 200:
                providers = collection(data)
                if any(str(p.get("id", "")).lower().startswith("/serviceproviders/") for p in providers):
                    return providers
            elif status not in (404, 503):
                raise SystemExit(f"Catalog returned HTTP {status}.")
        except (HTTPException, OSError):
            pass
        time.sleep(1)
    raise SystemExit("Timed out waiting for the local service provider catalog.")


def callback_path(port):
    route = BASE + "/workflows/MatchFile/triggers/manual/listCallbackUrl" + VERSION
    status, data = request(port, route, {})
    require(status == 200, f"Callback discovery returned HTTP {status}.")
    result = json.loads(data)
    url = urlsplit(result["value"])
    require(result.get("method", "POST").upper() == "POST" and url.scheme == "http"
            and url.hostname in ("127.0.0.1", "localhost", "::1") and url.port == port
            and url.username is None and not url.fragment and url.path.startswith("/")
            and not url.path.startswith("//"), "Rejected unexpected callback.")
    return url.path + ("?" + url.query if url.query else "")


def verify(port, wait, absent, *, catalog_only=False):
    providers = wait_for_catalog(port, wait)
    found = any(str(p.get("id", "")).lower() == PROVIDER.lower() for p in providers)
    if absent:
        require(not found, "LogicRegex unexpectedly present in the control host.")
        print("Control host catalog available. LogicRegex absent.")
        return
    require(found, "LogicRegex missing from the local provider catalog.")
    route = BASE + "/operationGroups/logicRegex/operations/matchRegex" + VERSION
    status, data = request(port, route + "&%24expand=properties%2Fmanifest")
    require(status == 200, f"Operation discovery returned HTTP {status}.")
    operation = json.loads(data)
    require(operation["name"] == "matchRegex", "Wrong operation in catalog.")
    manifest = operation["properties"].get("manifest")
    require(isinstance(manifest, dict), "Operation found but its expanded manifest is missing.")
    fields = manifest["inputs"]["properties"]
    for name, kind in (("text", "string"), ("pattern", "string"), ("caseSensitive", "boolean")):
        require(fields[name]["type"] == kind, f"Unexpected input type for {name}.")
    output = manifest["outputs"]["properties"]["body"]["properties"]["isMatch"]
    require(output["type"] == "boolean", "Expected a boolean body.isMatch.")
    print("LogicRegex provider and matchRegex manifest verified.")
    if catalog_only:
        return
    path = callback_path(port)
    for label, body, expected, result in (
        ("match", {"text": "REPORT_20261228.csv"}, 200, {"isMatch": True}),
        ("case mismatch", {"text": "report_20261228.csv"}, 200, {"isMatch": False}),
        ("missing text", {}, 400, {"error": "InvalidInput"}),
    ):
        status, data = request(port, path, body)
        require(status == expected, f"{label} returned HTTP {status}, expected {expected}.")
        actual = json.loads(data)
        require(actual == result and (expected != 200 or type(actual["isMatch"]) is bool),
                f"Unexpected response for {label}.")
        print(f"Verified {label} (HTTP {status}).")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    ports = parser.add_mutually_exclusive_group()
    ports.add_argument("--port", type=int, default=7071, help="Runtime port for workflow tests (default 7071)")
    ports.add_argument("--designer-port", type=int, help="Check only the VS Code design-time catalog and manifest using GET")
    parser.add_argument("--wait-seconds", type=int, default=60)
    parser.add_argument("--expect-absent", action="store_true", help="Check a clean control host only.")
    args = parser.parse_args(argv)
    designer = args.designer_port is not None
    port = args.designer_port if designer else args.port
    if not 1 <= port <= 65535 or not 1 <= args.wait_seconds <= 600:
        parser.error("Use a port in 1..65535 and a wait in 1..600 seconds.")
    try:
        if designer:
            print(f"Checking design-time metadata on 127.0.0.1:{port} (GET only).")
        verify(port, args.wait_seconds, args.expect_absent, catalog_only=designer)
    except (HTTPException, OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        # Exceptions can contain the signed callback URL or raw run data.
        raise SystemExit("Local host request failed or returned an unexpected response.") from None


if __name__ == "__main__":
    main()

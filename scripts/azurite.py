"""Configure just the sample's ignored settings for a non-default local Queue port."""

import argparse
import json
from pathlib import Path
import tempfile

APP = Path(__file__).resolve().parents[1] / "examples" / "LogicApp"
# Published emulator fixture, only valid for local development.
# https://learn.microsoft.com/azure/storage/common/storage-connect-azurite
EMULATOR_KEY = "Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw=="


def storage(port):
    if not 1 <= port <= 65535 or port in (10000, 10002, 7071):
        raise ValueError("Choose a valid port distinct from Blob, Table and the host.")
    return (
        f"DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey={EMULATOR_KEY};"
        "BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;"
        f"QueueEndpoint=http://127.0.0.1:{port}/devstoreaccount1;"
        "TableEndpoint=http://127.0.0.1:10002/devstoreaccount1;"
    )


def configure(folder, port):
    connection = storage(port)
    path = folder / "local.settings.json"
    source = path if path.exists() else folder / "local.settings.example.json"
    settings = json.loads(source.read_text(encoding="utf-8-sig"))
    values = settings["Values"]
    current = values.get("AzureWebJobsStorage", "")
    if settings.get("IsEncrypted") or current not in ("", "UseDevelopmentStorage=true", connection):
        raise ValueError("Existing custom storage or encrypted settings. No changes made.")
    values["AzureWebJobsStorage"] = connection
    values.setdefault("APP_KIND", "workflowApp")
    values.setdefault("FUNCTIONS_WORKER_RUNTIME", "dotnet-isolated")
    if values["FUNCTIONS_WORKER_RUNTIME"] != "dotnet-isolated":
        raise ValueError("Check the sample worker runtime before changing storage. No changes made.")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        output = Path(tmp) / path.name
        output.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
        output.replace(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", type=int, help="Azurite Queue port")
    args = parser.parse_args()
    try:
        configure(APP, args.port)
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as error:
        parser.error(str(error) if type(error) is ValueError else "Check the sample's local settings file.")
    print(f"Local sample uses Blob 10000, Queue {args.port} and Table 10002. Rebuild the example.")

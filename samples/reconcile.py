"""Fetch fictional licensing data over local HTTP, then reconcile it in SQLite."""

from collections import Counter
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
from threading import Thread
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent


class LicenseAPI(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/licenses":
            self.send_error(404)
            return
        payload = (ROOT / "licenses.json").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        pass


def fetch_sample():
    with ThreadingHTTPServer(("127.0.0.1", 0), LicenseAPI) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with urlopen(f"http://127.0.0.1:{server.server_port}/licenses", timeout=5) as response:
                return json.load(response)["licenses"]
        finally:
            server.shutdown()
            worker.join()


def text_value(value):
    return value.strip() or None if isinstance(value, str) else None


def validate(records):
    identifiers = Counter(text_value(row.get("license_id")) for row in records)
    for number, row in enumerate(records, 1):
        license_id = text_value(row.get("license_id"))
        project_id = text_value(row.get("project_id"))
        charge = row.get("charge_cents")
        reason = None
        if license_id is None:
            reason = "License ID missing"
        elif identifiers[license_id] > 1:
            reason = "Duplicate license ID"
        elif type(charge) is not int or charge < 0:
            reason = "Invalid charge"
        elif row.get("project_id") is not None and project_id is None:
            reason = "Invalid project ID"
        yield number, license_id, project_id, charge if type(charge) is int else None, reason


def reconcile(records):
    with closing(sqlite3.connect(":memory:")) as database:
        database.row_factory = sqlite3.Row
        database.execute("""
            CREATE TABLE staged_licenses (
                record_number INTEGER PRIMARY KEY,
                license_id TEXT,
                project_id TEXT,
                charge_cents INTEGER,
                reason TEXT
            )
        """)
        database.executemany("INSERT INTO staged_licenses VALUES (?, ?, ?, ?, ?)", validate(records))
        rows = [dict(row) for row in database.execute((ROOT / "reconcile.sql").read_text())]
    return {
        "records": rows,
        "counts": dict(Counter(row["status"] for row in rows)),
        "postable_cents": sum(row["postable_cents"] for row in rows),
    }


if __name__ == "__main__":
    print(json.dumps(reconcile(fetch_sample()), indent=2))

"""Send real StudyCoach traces to Sentry via a synchronous urllib transport.

The SDK's default background HTTP transport times out behind this VM's
egress proxy; a direct urllib POST to the ingest envelope endpoint works.
DSN comes only from SENTRY_DSN env. Usage: send_traces.py [runs]
"""
import io
import os
import sys
import urllib.request
from urllib.parse import urlparse

import sentry_sdk
from sentry_sdk.transport import Transport

import study_coach


class UrllibTransport(Transport):
    def __init__(self, dsn):
        self.dsn = dsn
        u = urlparse(dsn)
        self.url = f"https://{u.hostname}/api/{u.path.strip('/')}/envelope/"
        self.key = u.username
        self.sent = 0
        self.failed = 0

    def capture_envelope(self, envelope):
        buf = io.BytesIO()
        envelope.serialize_into(buf)
        raw = buf.getvalue()
        # Relay routing: ensure envelope header carries the DSN.
        head, _, rest = raw.partition(b"\n")
        import json as _json

        header = _json.loads(head)
        header.setdefault("dsn", self.dsn)
        raw = _json.dumps(header).encode() + b"\n" + rest
        req = urllib.request.Request(
            self.url,
            data=raw,
            headers={
                "Content-Type": "application/x-sentry-envelope",
                "X-Sentry-Auth": (
                    "Sentry sentry_version=7, "
                    f"sentry_key={self.key}, sentry_client=study-coach/0.1.0"
                ),
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                print(f"envelope -> HTTP {resp.status}")
                self.sent += 1
        except Exception as exc:  # noqa: BLE001
            print(f"envelope FAILED: {type(exc).__name__}: {exc}")
            self.failed += 1

    def kill(self):
        pass


def main():
    dsn = os.environ.get("SENTRY_DSN")
    if not dsn:
        sys.exit("SENTRY_DSN not set")
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    transport = UrllibTransport(dsn)
    assert study_coach.init_sentry(transport=transport)
    for i in range(runs):
        for version in ("v1", "v2"):
            out = study_coach.run(version)
            sentry_sdk.flush(timeout=5)
            print(version, out["conversation_id"], out["input_tokens"],
                  out["latency_ms"], out["tool_error"])
    print(f"sent={transport.sent} failed={transport.failed}")


if __name__ == "__main__":
    main()

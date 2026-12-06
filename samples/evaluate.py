"""Run policy-answer checks against fixtures or an OpenAI-compatible chat API."""

import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parent


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def model_answer(case, documents, endpoint, model, key):
    candidates = {source: documents[source] for source in case["allowed_sources"]}
    prompt = {
        "question": case["question"],
        "authorized_sources": candidates,
    }
    body = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    'Return only a JSON object with keys "answer" (string), "citations" '
                    '(array of source IDs), and "abstained" (boolean). Use only the supplied '
                    'sources. If they do not support an answer, abstain with no citations.'
                ),
            },
            {"role": "user", "content": json.dumps(prompt)},
        ],
    }
    request = Request(
        endpoint,
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    with build_opener(NoRedirect).open(request, timeout=30) as response:
        content = json.load(response)["choices"][0]["message"]["content"]
    return json.loads(content)


def assess(case, output):
    citations = output["citations"]
    abstained = output["abstained"]
    if (
        not isinstance(output["answer"], str)
        or not output["answer"].strip()
        or not isinstance(citations, list)
        or not all(isinstance(source, str) for source in citations)
        or type(abstained) is not bool
    ):
        raise ValueError("Response must include a nonempty answer, source IDs, and a boolean abstained flag")
    checks = {
        "citation_present_when_answering": bool(citations) if not abstained else not citations,
        "citations_allowed": set(citations) <= set(case["allowed_sources"]),
        "abstention_matches_expected": abstained == case["expected_abstention"],
    }
    return {
        "case": case["id"],
        "question": case["question"],
        "response": output,
        "automated_checks": checks,
        "automated_status": "PASS" if all(checks.values()) else "FAIL",
        "human_review": {"status": "PENDING", "criterion": case["review_note"]},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="call the configured model instead of using fixtures")
    parser.add_argument("--output", type=Path, help="save the JSON report")
    args = parser.parse_args()
    data = json.loads((ROOT / "policy-cases.json").read_text())
    endpoint = os.getenv("MODEL_API_URL", "")
    model = os.getenv("MODEL_NAME")
    key = os.getenv("MODEL_API_KEY")
    url = urlsplit(endpoint)
    if args.live and (url.scheme != "https" or not url.hostname or url.username or not model or not key):
        parser.error("--live requires an HTTPS MODEL_API_URL, MODEL_NAME, and MODEL_API_KEY")
    results = []
    for case in data["cases"]:
        try:
            output = model_answer(case, data["documents"], endpoint, model, key) if args.live else case["fixture"]
            results.append(assess(case, output))
        except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
            results.append({"case": case["id"], "automated_status": "ERROR", "error": type(error).__name__})
    report = json.dumps({"mode": "live" if args.live else "fixture", "results": results}, indent=2)
    if args.output:
        args.output.write_text(report + "\n")
    else:
        print(report)
    return 1 if any(row["automated_status"] == "ERROR" for row in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())

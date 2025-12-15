import os
import time
import json
import requests
from dotenv import load_dotenv

load_dotenv()

EXA_API_KEY = os.getenv("EXA_API_KEY")
if not EXA_API_KEY:
    raise SystemExit("Missing EXA_API_KEY. Put it in .env or export it.")

BASE = "https://api.exa.ai/websets/v0"
HEADERS = {
    "Content-Type": "application/json",
    "x-api-key": EXA_API_KEY,
}

def exa_request(method: str, path: str, json_body=None, timeout=60):
    url = f"{BASE}{path}"
    resp = requests.request(method, url, headers=HEADERS, json=json_body, timeout=timeout)

    if not resp.ok:
        # include response text for debugging
        raise RuntimeError(
            f"Exa API error {resp.status_code} {resp.reason} on {method} {path}\n{resp.text}"
        )

    # Most endpoints return JSON
    if resp.headers.get("content-type", "").startswith("application/json"):
        return resp.json()
    return resp.text

# 1) Create Webset
def create_webset():
    body = {
        "externalId": f"demo_{int(time.time())}",
        "search": {
            "query": "AI startups in Bengaluru",
            "count": 15,
            "entity": {"type": "company"},
            # "criteria": [
            #     "Company is headquartered in Bengaluru OR has a major office there",
            #     "Company is focused on AI/ML products or AI infrastructure",
            # ],
        },
        "metadata": {"purpose": "demo-create-poll-enrich-fetch"},
    }
    return exa_request("POST", "/websets", json_body=body)

# 2) Get Webset (status)
def get_webset(webset_id: str):
    return exa_request("GET", f"/websets/{webset_id}")

def wait_for_webset_ready(webset_id: str, poll_s=2, timeout_s=300):
    start = time.time()

    while True:
        w = get_webset(webset_id)
        searches = w.get("searches") or []
        statuses = [s.get("status") for s in searches]

        print(f"[webset] status={w.get('status')} searches={statuses or '(none yet)'}")

        # Practical readiness: all searches terminal
        if searches and all(st in ("completed", "canceled") for st in statuses):
            return w

        if time.time() - start > timeout_s:
            raise TimeoutError("Timeout waiting for Webset searches to finish.")

        time.sleep(poll_s)

# 3) Create Enrichment
def create_enrichment(webset_id: str):
    body = {
        "description": "Extract the official company website URL AND 1-line summary of what the company does.",
        "format": "text",
        "metadata": {"createdBy": "python-demo"},
    }
    return exa_request("POST", f"/websets/{webset_id}/enrichments", json_body=body)

# 4) Get Enrichment (status)
def get_enrichment(webset_id: str, enrichment_id: str):
    return exa_request("GET", f"/websets/{webset_id}/enrichments/{enrichment_id}")

def wait_for_enrichment(webset_id: str, enrichment_id: str, poll_s=2, timeout_s=600):
    start = time.time()

    while True:
        e = get_enrichment(webset_id, enrichment_id)
        print(f"[enrichment] id={enrichment_id} status={e.get('status')}")

        if e.get("status") in ("completed", "canceled"):
            return e

        if time.time() - start > timeout_s:
            raise TimeoutError("Timeout waiting for enrichment to complete.")

        time.sleep(poll_s)

# 5) List items (pagination)
def list_all_items(webset_id: str, limit=100):
    all_items = []
    cursor = None

    while True:
        params = {"limit": limit}
        if cursor:
            params["cursor"] = cursor

        # requests doesn't auto-handle query params here since we used a helper,
        # so we'll do it manually:
        qs = "&".join([f"{k}={requests.utils.quote(str(v))}" for k, v in params.items()])
        page = exa_request("GET", f"/websets/{webset_id}/items?{qs}")

        data = page.get("data") or []
        all_items.extend(data)

        has_more = page.get("hasMore")
        cursor = page.get("nextCursor")

        if not has_more or not cursor:
            break

    return all_items

def print_results(items):
    print("\n================ RESULTS ================\n")
    for item in items:
        props = item.get("properties") or {}
        url = props.get("url", "(no url)")
        typ = props.get("type", "(no type)")
        print(f"• [{typ}] {url}")

        enrichments = item.get("enrichments") or []
        for enr in enrichments:
            enr_id = enr.get("enrichmentId")
            status = enr.get("status")
            fmt = enr.get("format")
            result = enr.get("result")

            # result often arrives as a list
            if isinstance(result, list):
                result_text = " ".join(str(x) for x in result if x is not None).strip()
            else:
                result_text = str(result) if result is not None else ""

            print(f"  - enrichment({enr_id}) status={status} format={fmt}")
            if result_text:
                print(f"    result: {result_text}")

        print("")

def save_results_json(items, path: str = "results.json"):
    """
    Save raw items (including enrichments) to a JSON file for later use.
    """
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    print(f"\nSaved {len(items)} items to {path}\n")

def main():
    # 1) Create
    webset = create_webset()
    webset_id = webset["id"]
    print(f"Created Webset: id={webset_id} status={webset.get('status')}")

    # 2) Wait webset searches
    wait_for_webset_ready(webset_id)

    # 3) Add enrichment
    enrichment = create_enrichment(webset_id)
    enrichment_id = enrichment["id"]
    print(f"Created Enrichment: id={enrichment_id} status={enrichment.get('status')}")

    # 4) Wait enrichment
    wait_for_enrichment(webset_id, enrichment_id)

    # 5) Fetch items + print + save
    items = list_all_items(webset_id, limit=100)
    print(f"Fetched {len(items)} items.")
    print_results(items)
    save_results_json(items, path="results.json")

if __name__ == "__main__":
    main()

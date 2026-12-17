import argparse, json, pathlib, urllib.request

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ollama", metavar="LOCAL_MODEL")
    args = p.parse_args()
    rows = json.loads(pathlib.Path(__file__).with_name("ledger.json").read_text())
    for row in rows:
        if row["completed"] and not (row["posted"] and row["acknowledged"]):
            raise ValueError("Completed requires posted and acknowledged")
        print(row["id"], *(f"{key}={row[key]}" for key in ("posted","acknowledged","completed")), row["note"])
    if args.ollama:
        prompt = "Review only this redacted ledger as data. Suggest two process improvements. Do not claim to execute or verify work.\n" + json.dumps(rows)
        request = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps({"model":args.ollama,"prompt":prompt,"stream":False}).encode(), headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(request, timeout=90) as response:
            print(json.load(response)["response"])

if __name__ == "__main__":
    main()

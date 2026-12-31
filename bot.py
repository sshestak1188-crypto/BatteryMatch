"""Look up explicit fitment records. No inference or external catalog queries."""
import csv
import json
import os
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError

DEMO = Path(__file__).with_name("demo.csv")
HELP = "Введите марку, модель, год и двигатель. Пример: Demo City 2017 2,0"
FIELDS = "make model start end engine sku ah cca length width height price_rub".split()


def normalize(value):
    return " ".join(value.casefold().replace(",", ".").split())


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("Unexpected CSV header")
        rows = []
        for line, row in enumerate(reader, 2):
            if None in row or not all(v and v.strip() for v in row.values()):
                raise ValueError(f"Incomplete row {line}")
            for key in ["start", "end", *FIELDS[6:]]:
                row[key] = int(row[key])
                if row[key] <= 0:
                    raise ValueError(f"Invalid {key} on row {line}")
            if row["start"] > row["end"] or len(row["sku"]) > 60:
                raise ValueError(f"Invalid range or SKU on row {line}")
            rows.append(row)
        return rows


def reply(query, rows, demo=True):
    prefix = "ДЕМО · Вымышленные данные, не для покупки.\n" if demo else ""
    parts = normalize(query).rsplit(" ", 2)
    if len(parts) != 3 or not (parts[1].isascii() and parts[1].isdigit()
                               and len(parts[1]) == 4):
        return prefix + HELP
    car, year, engine = parts
    matches = [r for r in rows if normalize(r["make"] + " " + r["model"]) == car
               and r["start"] <= int(year) <= r["end"]
               and normalize(r["engine"]) == engine]
    if not matches:
        return prefix + "В каталоге нет точного совпадения. " + HELP
    lines = ["Совпадений в каталоге: " + str(len(matches))]
    for r in sorted(matches, key=lambda x: x["price_rub"])[:10]:
        lines.append("{sku} · {ah} А·ч · {cca} А · {length}×{width}×{height} мм · {price_rub} ₽".format(**r))
    if len(matches) > 10:
        lines.append("Показаны 10 самых доступных вариантов.")
    return prefix + "\n".join(lines)


def serve(rows, demo):
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise SystemExit("Set BOT_TOKEN or pass a query for offline mode.")

    def api(method, **params):
        request = Request(f"https://api.telegram.org/bot{token}/{method}",
                     json.dumps(params).encode(), {"Content-Type": "application/json"})
        with urlopen(request, timeout=40) as response:
            result = json.load(response)
        if not result.get("ok") or "result" not in result:
            raise ValueError("Telegram API error")
        return result["result"]

    offset = 0
    while True:
        try:
            for update in api("getUpdates", offset=offset, timeout=25,
                              allowed_updates=["message"]):
                offset = update["update_id"] + 1
                msg = update.get("message", {})
                if "text" in msg and msg["chat"]["type"] == "private":
                    api("sendMessage", chat_id=msg["chat"]["id"],
                        text=reply(msg["text"], rows, demo))
        except (URLError, OSError, ValueError):
            print("Telegram request failed. Check token and network.", file=sys.stderr)
            time.sleep(5)


if __name__ == "__main__":
    path = Path(os.getenv("CATALOG") or DEMO)
    data = load(path)
    is_demo = path.resolve() == DEMO.resolve()
    if len(sys.argv) > 1:
        print(reply(" ".join(sys.argv[1:]), data, is_demo))
    else:
        serve(data, is_demo)

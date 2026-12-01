import argparse
import json
import logging
import sys
from datetime import datetime

from uptime import check

logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
    # format="%(asctime)s %(levelname)s %(message)s"
)
log = logging.getLogger("uptime")


def load_config(path: str) -> list:
    with open(path) as f:
        return json.load(f)["targets"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Health check API")
    parser.add_argument("--config", required=True, help="ชื่อไฟล์")
    parser.add_argument("--timeout", default=3, type=int, help="เวลาในการรอตอบกลับแต่ระรอบ")
    parser.add_argument("--retries", default=1, type=int, help="จำนวนครั้งที่ลองใหม่")
    parser.add_argument("--output", help="แสดง")
    args = parser.parse_args()

    try:
        items = load_config(args.config)
    except (OSError, ValueError, KeyError) as exc:
        print(f"bad config: {exc}", file=sys.stderr)
        return 2
    log.info("loaded %s targets", len(items))

    results = []
    for item in items:
        log.info("checking %s", item["name"])
        result = check(
            item["name"], item["url"], item.get("expect_status", 200), args.timeout, args.retries
        )
        results.append(result)
        if not result["ok"]:
            log.warning("target %s is DOWN", result["url"])
            # return 1

    total = len(results)
    up = sum(1 for r in results if r["ok"])
    report = {
        "checked_at": datetime.now().astimezone().isoformat(),
        "results": results,
        "summary": {"total": total, "up": up, "down": total - up},
    }
    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w") as f:
            f.write(text)
    else:
        print(text)

    if (total - up) != 0:
        return 1
    else:
        return 0


if __name__ == "__main__":
    sys.exit(main())

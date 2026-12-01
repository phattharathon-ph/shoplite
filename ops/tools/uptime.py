import time
import urllib.error
import urllib.request


def fetch(url: str, timeout: float) -> int:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code


def check(name: str, url: str, expect: int, timeout: float, retries: int) -> dict:
    status, error, attempts = None, None, 0
    for i in range(retries + 1):
        attempts += 1
        start = time.perf_counter()
        try:
            status, error = fetch(url, timeout), None
        except OSError as exc:
            status, error = None, str(exc)

        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        if status == expect:
            break
        if i < retries:
            time.sleep(0.5 * 2**i)
    return {
        "name": name,
        "url": url,
        "ok": status == expect,
        "status": status,
        "attempts": attempts,
        "latency_ms": latency_ms,
        "error": error,
    }


# if __name__ == "__main__":

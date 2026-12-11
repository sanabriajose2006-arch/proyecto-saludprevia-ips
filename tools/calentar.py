"""Despierta los servicios gratuitos en Render antes de la sustentación.

Uso:
  python tools/calentar.py https://saludprevia-agenda.onrender.com https://saludprevia-citas.onrender.com https://saludprevia-bff.onrender.com
"""

import sys
import time
import httpx


def main() -> None:
    if len(sys.argv) < 2:
        print("Uso: python tools/calentar.py <url1> <url2> ...")
        sys.exit(1)

    for url in sys.argv[1:]:
        inicio = time.time()
        target = url.rstrip("/") + "/health/live"
        for _ in range(15):
            try:
                r = httpx.get(target, timeout=30)
                print(f"{url}: HTTP {r.status_code} en {time.time() - inicio:.1f}s")
                if r.status_code == 200:
                    break
            except httpx.HTTPError as exc:
                print(f"{url}: esperando ({type(exc).__name__})...")
            time.sleep(5)


if __name__ == "__main__":
    main()

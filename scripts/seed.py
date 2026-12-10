"""Script de verificación de datos iniciales (seed)."""
import urllib.request
import json

BASE_URL = "http://localhost/bff/v1"


def main():
    with urllib.request.urlopen(f"{BASE_URL}/cupos", timeout=5) as resp:
        cupos = json.loads(resp.read().decode("utf-8"))
    print(f"Cupos disponibles en SaludPrevia IPS: {len(cupos)}")
    for c in cupos:
        print(f" - {c['id']} | {c['sede_id']} | {c['especialidad']} | {c['profesional_nombre']}")


if __name__ == "__main__":
    main()

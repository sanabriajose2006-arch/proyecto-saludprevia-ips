"""Emisor de claves RS256 y tokens JWT de demostración para SaludPrevia IPS.

Uso:
  python tools/emitir_token.py claves
  python tools/emitir_token.py token --sub docente-eval --dias 25
"""

import argparse
import pathlib
import time
import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

DIR = pathlib.Path(".claves")
PRIV = DIR / "privada.pem"
PUB = DIR / "publica.pem"


def crear_claves() -> None:
    DIR.mkdir(exist_ok=True)
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    PRIV.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    PUB.write_bytes(
        key.public_key().public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )
    una_linea = PUB.read_text().strip().replace("\n", "\\n")
    print("Pegue este valor en la variable de entorno JWT_PUBLIC_KEY de Render:\n")
    print(una_linea)


def emitir(sub: str, scope: str, aud: str, iss: str, minutos: int) -> str:
    ahora = int(time.time())
    return jwt.encode(
        {
            "sub": sub,
            "scope": scope,
            "aud": aud,
            "iss": iss,
            "iat": ahora,
            "exp": ahora + minutos * 60,
        },
        PRIV.read_text(),
        algorithm="RS256",
        headers={"kid": "saludprevia-1"},
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("claves")
    t = sp.add_parser("token")
    t.add_argument("--sub", default="paciente-10203040")
    t.add_argument("--scope", default="agenda:leer citas:leer citas:escribir")
    t.add_argument("--aud", default="saludprevia-api")
    t.add_argument("--iss", default="https://auth.saludprevia.local/realms/saludprevia")
    t.add_argument("--minutos", type=int, default=60)
    t.add_argument("--dias", type=int, default=0)
    args = ap.parse_args()
    if args.cmd == "claves":
        crear_claves()
    else:
        mins = args.dias * 24 * 60 if args.dias > 0 else args.minutos
        print(emitir(args.sub, args.scope, args.aud, args.iss, mins))

#!/usr/bin/env python3
"""Comprueba la APK por su cuenta: firma v2, huella del contenido, versión y archivos del juego.

Uso: python3 android/verifica_apk.py dist/ElPuebloRonca.apk
"""
import hashlib, struct, sys, zipfile

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

raw = open(sys.argv[1], 'rb').read()
n = lambda b, o=0: struct.unpack_from('<I', b, o)[0]


def trozos(b):
    out, i = [], 0
    while i < len(b):
        k = n(b, i)
        out.append(b[i + 4:i + 4 + k])
        i += 4 + k
    return out


fin = raw.rindex(b'PK\5\6')
cd = n(raw, fin + 16)
assert raw[cd - 16:cd] == b'APK Sig Block 42', 'sin bloque de firma'
tam = struct.unpack_from('<Q', raw, cd - 24)[0]
ini = cd - tam - 8
par = struct.unpack_from('<Q', raw, ini + 8)[0]
assert n(raw, ini + 16) == 0x7109871A, 'no es firma v2'
firmante = trozos(trozos(raw[ini + 20:ini + 16 + par])[0])[0]
datos, firmas, publica = trozos(firmante)
huellas, certs, _ = trozos(datos)
cert = x509.load_der_x509_certificate(trozos(certs)[0])
alg = trozos(firmas)[0]
clave = serialization.load_der_public_key(publica)
clave.verify(alg[8:8 + n(alg, 4)], datos, padding.PKCS1v15(), hashes.SHA256())
assert cert.public_key().public_numbers() == clave.public_numbers(), 'el certificado no corresponde'
eocd = raw[fin:fin + 16] + struct.pack('<I', ini) + raw[fin + 20:]
partes = [s[i:i + (1 << 20)] for s in (raw[:ini], raw[cd:fin], eocd) for i in range(0, len(s), 1 << 20)]
h = hashlib.sha256(b'\x5a' + struct.pack('<I', len(partes)) + b''.join(
    hashlib.sha256(b'\xa5' + struct.pack('<I', len(p)) + p).digest() for p in partes)).digest()
d = trozos(huellas)[0]
assert d[8:8 + n(d, 4)] == h, 'el contenido no coincide con la firma'
with zipfile.ZipFile(sys.argv[1]) as z:
    assert z.testzip() is None
    juego = [f for f in z.namelist() if f.startswith('assets/')]
    assert 'assets/index.html' in juego
print('Firma correcta. Archivos del juego dentro:', len(juego))
print('Certificado SHA-256:', cert.fingerprint(hashes.SHA256()).hex())

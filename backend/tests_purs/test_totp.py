import base64
import re

from apps.accounts import totp

# Vecteur de test de la RFC 6238 (annexe B), SHA-1, clé ASCII « 12345678901234567890 »
SECRET_RFC = base64.b32encode(b"12345678901234567890").decode()


def test_vecteurs_rfc_6238():
    assert totp.code_pour_pas(SECRET_RFC, 59 // 30, chiffres=8) == "94287082"
    assert totp.code_pour_pas(SECRET_RFC, 1111111109 // 30, chiffres=8) == "07081804"
    assert totp.code_pour_pas(SECRET_RFC, 20000000000 // 30, chiffres=8) == "65353130"


def test_verification_avec_fenetre():
    secret = totp.generer_secret()
    instant = 1_800_000_000
    pas = totp.pas_courant(instant)
    assert totp.verifier(secret, totp.code_pour_pas(secret, pas), instant=instant) == pas
    assert totp.verifier(secret, totp.code_pour_pas(secret, pas - 1), instant=instant) == pas - 1
    assert totp.verifier(secret, totp.code_pour_pas(secret, pas - 3), instant=instant) is None


def test_anti_rejeu():
    secret = totp.generer_secret()
    instant = 1_800_000_000
    pas = totp.pas_courant(instant)
    code = totp.code_pour_pas(secret, pas)
    assert totp.verifier(secret, code, dernier_pas=pas, instant=instant) is None
    assert totp.verifier(secret, code, dernier_pas=pas - 1, instant=instant) == pas


def test_formats_refuses():
    secret = totp.generer_secret()
    assert totp.verifier(secret, "") is None
    assert totp.verifier(secret, "12345") is None
    assert totp.verifier(secret, "abcdef") is None


def test_code_avec_espaces_accepte():
    secret = totp.generer_secret()
    instant = 1_800_000_000
    code = totp.code_pour_pas(secret, totp.pas_courant(instant))
    assert totp.verifier(secret, f"{code[:3]} {code[3:]}", instant=instant) is not None


def test_codes_de_secours():
    codes = totp.generer_codes_secours()
    assert len(codes) == 10 and len(set(codes)) == 10
    assert all(re.fullmatch(r"[A-Z2-9]{4}-[A-Z2-9]{4}", c) for c in codes)
    assert totp.empreinte_code_secours(codes[0].lower()) == totp.empreinte_code_secours(codes[0])


def test_uri_provisionnement():
    uri = totp.uri_provisionnement("ABC234", "a@b.sn", "Plateforme pedagogique")
    assert uri.startswith("otpauth://totp/Plateforme%20pedagogique%3Aa%40b.sn?secret=ABC234")
    assert "issuer=Plateforme%20pedagogique" in uri

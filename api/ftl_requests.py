"""Validate complete-load enquiry details for both ViaNordTrans APIs."""

import re
from datetime import date


FTL_SERVICE_LABEL = "Carga completa (FTL)"


def ftl_quote_fields(payload):
    if not isinstance(payload, dict) or payload.get("consent") is not True:
        raise ValueError("Acepta el uso de tus datos para tramitar la solicitud.")

    def field(key, label, limit, required=True):
        value = payload.get(key)
        if value is None:
            value = ""
        if not isinstance(value, str):
            raise ValueError(f"Revisa el campo {label}.")
        value = value.strip()
        if len(value) > limit or (required and not value):
            raise ValueError(f"Revisa el campo {label}.")
        return value

    email = field("email", "correo electrónico", 254)
    if not re.fullmatch(r"[^@\s<>\"']+@[^@\s<>\"']+\.[^@\s<>\"']+", email):
        raise ValueError("Indica un correo electrónico válido.")
    phone = field("telefono", "teléfono", 40)
    if not re.fullmatch(r"[0-9+(). -]{8,40}", phone) or len(re.sub(r"\D", "", phone)) < 8:
        raise ValueError("Indica un teléfono válido.")

    weight = payload.get("peso_kg")
    if isinstance(weight, bool) or not isinstance(weight, (int, float)) or not 0 < weight <= 100000:
        raise ValueError("Indica un peso válido en kg.")
    volume = payload.get("volumen_m3")
    if volume is not None and (
        isinstance(volume, bool) or not isinstance(volume, (int, float))
        or not 0 < volume <= 500
    ):
        raise ValueError("Indica un volumen válido en m³.")
    preferred_date = field("fecha_preferida", "fecha de recogida", 10, required=False)
    if preferred_date:
        try:
            preferred_date = date.fromisoformat(preferred_date).isoformat()
        except ValueError:
            raise ValueError("Indica una fecha de recogida válida.") from None

    cargo = field("mercancia", "mercancía", 160)
    comments = field("comentarios", "observaciones", 1500, required=False)
    details = f"{FTL_SERVICE_LABEL} · Mercancía: {cargo}"
    if comments:
        details += f" · Observaciones: {comments}"

    # Store FTL enquiries with the existing B2B request type and retain their service in the description.
    return {
        "tipo": "b2b",
        "servicio": "ftl",
        "nombre": field("nombre", "nombre", 160),
        "empresa": field("empresa", "empresa", 160, required=False) or None,
        "email": email,
        "telefono": phone,
        "origen": field("origen", "origen", 160),
        "destino": field("destino", "destino", 160),
        "peso_kg": weight,
        "volumen_m3": volume,
        "fecha_preferida": preferred_date or None,
        "descripcion": details,
    }

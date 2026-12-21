"""Route minimum and progressive groupage tariff for ViaNordTrans."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import math
from unicodedata import normalize

ZONES = [
    {
        "id": 1,
        "name": "Girona, Empordà y Garrotxa",
        "coverage": "Gironès, Costa Brava, Banyoles y Olot, corredor de Figueres a La Jonquera y Maçanet de la Selva",
        "towns": """Agullana|Aiguaviva|Albons|Amer|Anglès|Argelaguer|Avinyonet de Puigventós|Banyoles|Bàscara|Begur|Bellcaire d'Empordà|Besalú|Bescanó|Beuda|Biure|Blanes|Bordils|Borrassà|Brunyola i Sant Martí Sapresa|Cabanelles|Cabanes|Caldes de Malavella|Calonge i Sant Antoni|Camós|Campllong|Capmany|Cassà de la Selva|Castell d'Aro|Castell-Platja d'Aro|Castellfollit de la Roca|Castelló d'Empúries|Celrà|Cervià de Ter|Colomers|Corçà|Cornellà del Terri|Crespià|Cruïlles|Cruïlles, Monells i Sant Sadurní de l'Heura|el Far d'Empordà|Empuriabrava|Esponellà|Figueres|Flaçà|Foixà|Fontanilles|Fontcoberta|Forallac|Fornells de la Selva|Garrigàs|Garrigoles|Girona|Gualta|Jafre|Juià|l'Armentera|L'Escala|La Bisbal d'Empordà|La Cellera de Ter|La Jonquera|la Tallada d'Empordà|La Vall d'en Bas|la Vall de Bianya|les Planes d'Hostoles|Les Preses|Lladó|Llagostera|Llambilles|Llers|Lloret de Mar|Maçanet de la Selva|Maià de Montcal|Massanes|Monells|Mont-ras|Montagut i Oix|Navata|Olot|Ordis|Palafrugell|Palamós|Palau de Santa Eulàlia|Palau-sator|Palau-saverdera|Palol de Revardit|Pals|Pau|Peralada|Platja d'Aro|Pont de Molins|Pontós|Porqueres|Quart|Regencós|Riudarenes|Riudellots de la Selva|Sales de Llierca|Salt|Sant Andreu Salou|Sant Feliu de Buixalleu|Sant Feliu de Guíxols|Sant Feliu de Pallerols|Sant Ferriol|Sant Gregori|Sant Jaume de Llierca|Sant Joan de Mollet|Sant Joan les Fonts|Sant Jordi Desvalls|Sant Julià de Ramis|Sant Julià del Llor i Bonmatí|Sant Miquel de Fluvià|Sant Mori|Sant Pere Pescador|Santa Coloma de Farners|Santa Cristina d'Aro|Santa Llogaia d'Àlguema|Sarrià de Ter|Saus, Camallera i Llampaies|Serinyà|Serra de Daró|Sils|Tordera|Torrent|Torroella de Fluvià|Torroella de Montgrí|Tortellà|Tossa de Mar|Ullà|Ullastret|Ultramort|Vall-llobrega|Ventalló|Verges|Vidreres|Vila-sacra|Vilabertran|Vilablareix|Viladamat|Viladasens|Vilademuls|Vilafant|Vilamacolum|Vilamalla|Vilanant|Vilaür|Vilobí d'Onyar|Vilopriu""",
    },
    {
        "id": 2,
        "name": "Maresme, Vic y ramales de Girona",
        "coverage": "Roses y Alt Empordà interior, Maresme, Vic y alrededores, y entrada norte de Barcelona y del Vallès",
        "towns": """Albanyà|Alella|Arbúcies|Arenys de Mar|Arenys de Munt|Argentona|Badalona|Barberà del Vallès|Boadella i les Escaules|Breda|Cabrera de Mar|Cabrils|Cadaqués|Calella|Calldetenes|Campins|Canet d'Adri|Canet de Mar|Cantallops|Cardedeu|Castellar del Vallès|Centelles|Cerdanyola del Vallès|Colera|Darnius|Dosrius|El Masnou|el Port de la Selva|Espolla|Fogars de la Selva|Fogars de Montclús|Folgueroles|Fortià|Garriguella|Granollers|Gualba|Gurb|Hostalric|La Garriga|La Llagosta|la Pera|la Roca del Vallès|la Selva de Mar|La Vajol|Les Franqueses del Vallès|Llançà|Llinars del Vallès|Maçanet de Cabrenys|Madremanya|Malgrat de Mar|Malla|Manlleu|Martorelles|Masarac|Mataró|Mieres|Mollet de Peralada|Mollet del Vallès|Montcada i Reixac|Montmeló|Montornès del Vallès|Muntanyola|Òrrius|Osor|Palafolls|Parets del Vallès|Parlavà|Pedret i Marzà|Pineda de Mar|Portbou|Premià de Dalt|Premià de Mar|Rabós|Riells i Viabrea|Ripollet|Riudaura|Roda de Ter|Roses|Rupià|Rupit i Pruit|Sabadell|Sant Adrià de Besòs|Sant Andreu de Llavaneres|Sant Aniol de Finestres|Sant Bartomeu del Grau|Sant Cebrià de Vallalta|Sant Celoni|Sant Climent Sescebes|Sant Cugat del Vallès|Sant Hilari Sacalm|Sant Hipòlit de Voltregà|Sant Iscle de Vallalta|Sant Llorenç de la Muga|Sant Martí de Llémena|Sant Martí Vell|Sant Miquel de Campmajor|Sant Pol de Mar|Sant Vicenç de Montalt|Santa Coloma de Gramenet|Santa Eugènia de Berga|Santa Eulàlia de Riuprimer|Santa Maria de Palautordera|Santa Pau|Santa Susanna|Siurana|Susqueda|Taradell|Teià|Terrades|Tona|Torelló|Vallgorguina|Vic|Vidrà|Vilajuïga|Vilalba Sasserra|Vilanova del Vallès|Vilassar de Dalt|Vilassar de Mar""",
    },
    {
        "id": 3,
        "name": "Barcelona y área metropolitana oeste",
        "coverage": "Barcelona, L’Hospitalet, Baix Llobregat, Rubí y Terrassa",
        "towns": """Barcelona|Castelldefels|Cornellà de Llobregat|El Prat de Llobregat|Esplugues de Llobregat|Gavà|L'Hospitalet de Llobregat|Martorell|Olesa de Montserrat|Rubí|Sant Andreu de la Barca|Sant Boi de Llobregat|Sant Feliu de Llobregat|Terrassa|Viladecans""",
    },
    {
        "id": 4,
        "name": "Interior y Pirineo",
        "coverage": "Bages, Ripollès, Cerdanya, Cataluña central y corredor de Lleida",
        "towns": """Agramunt|Alcarràs|Almacelles|Alp|Alpicat|Artés|Artesa de Segre|Bagà|Balaguer|Bellpuig|Bellver de Cerdanya|Bellvís|Berga|Campdevànol|Campelles|Camprodon|Capellades|Cardona|Cervera|El Pont de Suert|Ger|Gironella|Golmés|Gombrèn|Guardiola de Berguedà|Guils de Cerdanya|Guissona|Igualada|La Seu d'Urgell|Les Borges Blanques|les Llosses|Linyola|Llanars|Lleida|Llívia|Manresa|Masquefa|Mollerussa|Molló|Navàs|Òdena|Ogassa|Pardines|Piera|Planoles|Ponts|Puig-reig|Puigcerdà|Queralbs|Ribes de Freser|Ripoll|Sallent|Sant Fruitós de Bages|Sant Joan de les Abadesses|Sant Joan de Vilatorrada|Sant Llorenç de Morunys|Sant Pau de Segúries|Setcases|Solsona|Sort|Soses|Súria|Tàrrega|Torrefarrera|Toses|Tremp|Vallfogona de Ripollès|Vielha|Vielha e Mijaran|Vilallonga de Ter|Vilanova del Camí""",
    },
    {
        "id": 5,
        "name": "Corredor sur y Terres de l’Ebre",
        "coverage": "Garraf, Penedès, Tarragona y Terres de l’Ebre",
        "towns": """Alcanar|Alcover|Altafulla|Amposta|Batea|Calafell|Cambrils|Constantí|Cornudella de Montsant|Cubelles|Cunit|Deltebre|El Pla de Santa Maria|El Vendrell|Falset|Flix|Gandesa|Horta de Sant Joan|L'Aldea|L'Ampolla|L'Arboç|l'Espluga de Francolí|La Canonja|la Ràpita|La Selva del Camp|La Sénia|Marçà|Mont-roig del Camp|Montblanc|Móra d'Ebre|Móra la Nova|Reus|Riudoms|Roquetes|Salou|Sant Carles de la Ràpita|Sant Sadurní d'Anoia|Sitges|Tarragona|Torredembarra|Tortosa|Ulldecona|Valls|Vila-seca|Vilafranca del Penedès|Vilanova i la Geltrú""",
    },
]

WEIGHT_FACTORS = (
    (Decimal("500"), Decimal("1")),
    (Decimal("750"), Decimal("1.2")),
    (Decimal("1000"), Decimal("1.5")),
    (Decimal("1300"), Decimal("1.8")),
)
MAX_LINES = 20
MAX_AUTOMATIC_ORIGIN_ZONE = 3


def normalize_town(value):
    text = normalize("NFD", str(value or "").strip().casefold())
    text = "".join(char for char in text if not char.startswith("\u0300"))
    return "".join(char for char in text if char.isalnum())


TOWN_TO_ZONE = {
    normalize_town(town): zone["id"]
    for zone in ZONES
    for town in zone["towns"].split("|")
}


# Un mínimo por recorrido, no la suma de las zonas de carga y descarga.
# Fuera de estos cruces, sólo se calcula si hay una excepción de municipio.
GROUPAGE_ZONE_MINIMUMS = {
    (1, 1): 60,
    (1, 2): 92,
    (1, 3): 96,
    (2, 2): 126,
    (2, 3): 136,
    (3, 3): 156,
}
GROUPAGE_ROUTE_MINIMUMS = {
    (normalize_town(origin), normalize_town(destination)): minimum
    for origin, destination, minimum in (
        ("Barcelona", "Olot", 90),
        ("Parets del Vallès", "Manresa", 150),
        ("Barcelona", "Vic", 166),
        ("Girona", "Vilafranca del Penedès", 156),
    )
}


def groupage_minimum(origin, destination, origin_zone, destination_zone):
    if origin_zone is None or destination_zone is None:
        return None
    route = (normalize_town(origin), normalize_town(destination))
    return GROUPAGE_ROUTE_MINIMUMS.get(
        route, GROUPAGE_ZONE_MINIMUMS.get(tuple(sorted((origin_zone, destination_zone))))
    )


MAX_TIERED_PALLETS = Decimal("12")
MAX_RIGID_CARGO_KG = Decimal("6000")


def tiered_amount(billed, minimum):
    amount = Decimal(minimum)
    for start, end, rate in ((1, 4, 20), (4, 8, 15), (8, 12, 10)):
        amount += max(Decimal(0), min(billed, Decimal(end)) - start) * rate
    return _money(amount)


def public_zones():
    return [
        {key: value for key, value in zone.items() if key != "towns"}
        for zone in ZONES
    ]


def public_towns():
    return [
        {"name": town, "zone": zone["id"]}
        for zone in ZONES
        for town in zone["towns"].split("|")
    ]


def decimal_value(value, label, minimum, maximum=None):
    try:
        result = Decimal(str(value).strip().replace(",", "."))
    except (InvalidOperation, AttributeError, ValueError):
        raise ValueError(f"{label}: introduce un número válido.")
    try:
        representable = math.isfinite(float(result))
    except (OverflowError, ValueError):
        representable = False
    if not result.is_finite() or not representable or result < minimum:
        raise ValueError(f"{label}: debe ser igual o superior a {minimum}.")
    if maximum is not None and result > maximum:
        raise ValueError(f"{label}: no puede superar {maximum}.")
    return result


def json_number(value, label):
    try:
        number = float(value)
    except (OverflowError, TypeError, ValueError):
        raise ValueError(f"{label}: la cantidad es demasiado grande para calcularla.")
    if not math.isfinite(number):
        raise ValueError(f"{label}: la cantidad es demasiado grande para calcularla.")
    return number


def _money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_pallet_quote(lines):
    if not isinstance(lines, list) or not 1 <= len(lines) <= MAX_LINES:
        raise ValueError(f"El presupuesto debe contener entre 1 y {MAX_LINES} líneas.")

    calculated = []
    input_pallets = Decimal("0")
    billable_pallets = Decimal("0")
    total = Decimal("0")
    consultation_required = False
    total_weight_kg = Decimal("0")

    for index, line in enumerate(lines, start=1):
        if not isinstance(line, dict):
            raise ValueError(f"La línea {index} no es válida.")
        origin = str(line.get("origin", "")).strip()
        if len(origin) > 160:
            raise ValueError(f"El origen de la línea {index} es demasiado largo.")
        if not origin:
            raise ValueError(f"Selecciona el origen de la línea {index}.")
        origin_manual = line.get("origin_manual") is True
        origin_zone_id = None
        origin_requires_consultation = origin_manual
        consultation_reasons = []
        if origin_manual:
            consultation_reasons.append("Origen fuera del corredor: presupuesto aparte")
        else:
            origin_zone_id = TOWN_TO_ZONE.get(normalize_town(origin))
            if origin_zone_id is None:
                raise ValueError(
                    f"El origen de la línea {index} debe elegirse de la lista o solicitarse como presupuesto aparte."
                )
            origin = next(
                town for zone in ZONES
                for town in zone["towns"].split("|")
                if normalize_town(town) == normalize_town(origin)
            )
            if origin_zone_id > MAX_AUTOMATIC_ORIGIN_ZONE:
                origin_requires_consultation = True
                consultation_reasons.append(
                    f"Origen fuera del corredor automático (zona {origin_zone_id}): presupuesto aparte"
                )

        town_name = str(line.get("town", "")).strip()
        if not town_name or len(town_name) > 160:
            raise ValueError(f"Indica un destino válido para la línea {index}.")
        town_manual = line.get("town_manual") is True
        zone_id = None
        zone = None
        if town_manual:
            consultation_reasons.append("Destino a consultar con ViaNordTrans")
        else:
            zone_id = TOWN_TO_ZONE.get(normalize_town(town_name))
            if zone_id is None:
                raise ValueError(f"El destino de la línea {index} no está en las zonas de reparto.")
            zone = ZONES[zone_id - 1]
            town_name = next(
                town for town in zone["towns"].split("|")
                if normalize_town(town) == normalize_town(town_name)
            )
        pallets = decimal_value(
            line.get("pallets"), f"Número de palés, línea {index}",
            Decimal("0.1"),
        )
        weight = decimal_value(
            line.get("weight_kg"), f"Peso por palé, línea {index}", Decimal("1"),
        )
        minimum = groupage_minimum(origin, town_name, origin_zone_id, zone_id)
        tiered = minimum is not None
        if not tiered and not consultation_reasons:
            consultation_reasons.append("Recorrido sin tarifa automática: solicita un presupuesto a medida")
        line_weight_kg = pallets * weight
        total_weight_kg += line_weight_kg
        if line_weight_kg > MAX_RIGID_CARGO_KG:
            consultation_reasons.append("La línea supera 6.000 kg: debemos confirmar el vehículo")
        if len(lines) > 1:
            consultation_reasons.append("Varias entregas o recogidas: valora el recorrido conjunto con ViaNordTrans")
        base_subtotal = subtotal = None
        if weight > Decimal("1300"):
            consultation_reasons.append("Más de 1.300 kg por palé")
            factor = None
            billed = None
        else:
            factor = next(multiplier for limit, multiplier in WEIGHT_FACTORS if weight <= limit)
            billed = pallets * factor
            if billed > MAX_TIERED_PALLETS:
                consultation_reasons.append("Más de 12 palés facturables: solicita una valoración de camión completo")
            if not consultation_reasons:
                try:
                    base_subtotal = Decimal(minimum)
                    subtotal = tiered_amount(billed, minimum)
                except InvalidOperation:
                    raise ValueError(f"El importe de la línea {index} es demasiado grande para calcularlo.")
        if consultation_reasons:
            consultation_required = True
        if billed is not None:
            billable_pallets += billed
        if subtotal is not None:
            total += subtotal

        input_pallets += pallets
        calculated.append({
            "origin": origin,
            "origin_manual": origin_manual,
            "origin_zone": origin_zone_id,
            "origin_requires_consultation": origin_requires_consultation,
            "consultation_reasons": consultation_reasons,
            "destination": town_name,
            "town_manual": town_manual,
            "zone": zone_id,
            "zone_name": zone["name"] if zone else None,
            "pricing_mode": "tiered" if tiered else "manual",
            "minimum_charge": minimum,
            "pallets": json_number(pallets, f"Número de palés, línea {index}"),
            "weight_kg_per_pallet": json_number(weight, f"Peso por palé, línea {index}"),
            "factor": json_number(factor, f"Factor de la línea {index}") if factor is not None else None,
            "billable_pallets": json_number(billed, f"Palés facturables, línea {index}") if billed is not None else None,
            "base_subtotal": json_number(base_subtotal, f"Base de la línea {index}") if base_subtotal is not None else None,
            "subtotal": json_number(subtotal, f"Subtotal de la línea {index}") if subtotal is not None else None,
            "consultation_required": bool(consultation_reasons),
        })

    priced_lines = [line for line in calculated if line["subtotal"] is not None]
    return {
        "lines": calculated,
        "line_count": len(calculated),
        "weight_kg": json_number(total_weight_kg, "Peso total"),
        "tiered_estimate": any(line["pricing_mode"] == "tiered" and line["subtotal"] is not None for line in calculated),
        "input_pallets": json_number(input_pallets, "Total de palés"),
        "billable_pallets": json_number(billable_pallets, "Total de palés facturables"),
        "total": json_number(_money(total), "Total") if priced_lines else None,
        "consultation_required": consultation_required,
        "currency": "EUR",
        "maximum_weight_kg_per_pallet": 1300,
    }


def describe_pallet_quote(quote, comments=""):
    details = ["Presupuesto calculado con la tarifa de ViaNordTrans."]
    if quote.get("tiered_estimate"):
        details.append("Estimación de grupaje, no aceptada como precio cerrado: confirmar disponibilidad de ruta.")
    for index, line in enumerate(quote["lines"], start=1):
        amount = (
            f"{line['subtotal']:.2f} €"
            if line["subtotal"] is not None
            else "CONSULTAR (" + "; ".join(line["consultation_reasons"]) + ")"
        )
        factor = line["factor"] if line["factor"] is not None else "consultar"
        billed = line["billable_pallets"] if line["billable_pallets"] is not None else "—"
        rate = "destino a consultar"
        if line.get("pricing_mode") == "tiered":
            rate = f"grupaje, mínimo del recorrido {line['minimum_charge']} € sin IVA"
        details.append(
            f"Línea {index}: {line['origin']} → {line['destination']} "
            f"({rate}), "
            f"{line['pallets']:g} palés × {line['weight_kg_per_pallet']:g} kg, "
            f"factor {factor}, {billed} palés facturables = {amount}"
        )
    if quote["consultation_required"]:
        details.append(
            "Incluye línea(s) pendientes de valoración manual; el total parcial mostrado no las incluye."
        )
    details.append(
        f"Palés introducidos: {quote['input_pallets']:g}; "
        f"palés facturables: {quote['billable_pallets']:g}."
    )
    if comments:
        details.append(f"Comentarios: {comments}")
    return "\n".join(details)

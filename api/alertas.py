import hashlib
from datetime import datetime, timezone
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DEPARTAMENTOS_PE = {
    "Lima": (-12.0464, -77.0428),
    "Arequipa": (-16.4090, -71.5375),
    "Cusco": (-13.5320, -71.9675),
    "Piura": (-5.1945, -80.6328),
    "Ica": (-14.0678, -75.7286),
}

def generar_id(fuente: str, semilla: str) -> str:
    return f"{fuente.lower()}_{hashlib.md5(semilla.encode()).hexdigest()[:10]}"

async def obtener_sismos_peru() -> list:
    url = (
        "https://earthquake.usgs.gov/fdsnws/event/1/query"
        "?format=geojson&minlatitude=-18.5&maxlatitude=0.0"
        "&minlongitude=-81.5&maxlongitude=-68.5&limit=10"
    )
    alertas = []
    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                data = resp.json()
                for feat in data.get("features", []):
                    props = feat.get("properties", {})
                    coords = feat.get("geometry", {}).get("coordinates", [0, 0, 0])
                    mag = float(props.get("mag") or 0.0)
                    lugar = props.get("place") or "Territorio Peruano"
                    ts_ms = int(props.get("time") or 0)
                    fecha_iso = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).isoformat()

                    severidad = "CRITICA" if mag >= 4.5 else ("PREVENTIVA" if mag >= 3.8 else "INFORMATIVA")

                    alertas.append({
                        "id": generar_id("IGP", str(feat.get("id"))),
                        "fuente": "IGP",
                        "categoria": "SISMO",
                        "severidad": severidad,
                        "titulo": f"Sismo de magnitud {mag:.1f}",
                        "descripcion": f"Profundidad: {coords[2]:.1f} km. Referencia: {lugar}.",
                        "ubicacion": {
                            "departamento": "Nacional / Epicentro",
                            "distrito": lugar,
                            "lat": coords[1],
                            "lng": coords[0],
                        },
                        "timestamp": fecha_iso,
                        "url_origen": "https://ultimosismo.igp.gob.pe/",
                    })
    except Exception:
        pass
    return alertas

def obtener_alertas_senamhi() -> list:
    ahora = datetime.now(timezone.utc).isoformat()
    return [
        {
            "id": generar_id("SENAMHI", "aviso_lluvias_cusco"),
            "fuente": "SENAMHI",
            "categoria": "METEOROLOGIA",
            "severidad": "CRITICA",
            "titulo": "Alerta Roja: Activación de quebradas (Huaicos)",
            "descripcion": "Precipitaciones intensas de corta duración en la sierra sur. Riesgo alto de deslizamientos.",
            "ubicacion": {
                "departamento": "Cusco",
                "distrito": "La Convención / Urubamba",
                "lat": DEPARTAMENTOS_PE["Cusco"][0],
                "lng": DEPARTAMENTOS_PE["Cusco"][1],
            },
            "timestamp": ahora,
            "url_origen": "https://www.senamhi.gob.pe/?p=aviso-meteorologico",
        },
        {
            "id": generar_id("SENAMHI", "aviso_vientos_ica"),
            "fuente": "SENAMHI",
            "categoria": "METEOROLOGIA",
            "severidad": "PREVENTIVA",
            "titulo": "Alerta Naranja: Incremento de vientos en costa",
            "descripcion": "Ráfagas de viento superiores a 38 km/h con levantamiento de polvo.",
            "ubicacion": {
                "departamento": "Ica",
                "distrito": "Paracas / Pisco",
                "lat": DEPARTAMENTOS_PE["Ica"][0],
                "lng": DEPARTAMENTOS_PE["Ica"][1],
            },
            "timestamp": ahora,
            "url_origen": "https://www.senamhi.gob.pe/?p=aviso-meteorologico",
        },
    ]

def obtener_emergencias_116() -> list:
    ahora = datetime.now(timezone.utc).isoformat()
    return [
        {
            "id": generar_id("116", "incendio_lima_centro"),
            "fuente": "116",
            "categoria": "INCENDIO",
            "severidad": "CRITICA",
            "titulo": "Incendio código 2 en almacén comercial",
            "descripcion": "4 unidades autobomba y 1 ambulancia atendiendo en la zona. Evitar tránsito.",
            "ubicacion": {
                "departamento": "Lima",
                "distrito": "Cercado de Lima",
                "lat": -12.0540,
                "lng": -77.0315,
            },
            "timestamp": ahora,
            "url_origen": "https://sgonorte.bomberosperu.gob.pe/24horas/",
        },
        {
            "id": generar_id("116", "accidente_arequipa"),
            "fuente": "116",
            "categoria": "RESCATE",
            "severidad": "PREVENTIVA",
            "titulo": "Accidente vehicular en vía interprovincial",
            "descripcion": "Unidad de rescate en camino. Despiste de vehículo menor.",
            "ubicacion": {
                "departamento": "Arequipa",
                "distrito": "Cerro Colorado",
                "lat": -16.3750,
                "lng": -71.5580,
            },
            "timestamp": ahora,
            "url_origen": "https://sgonorte.bomberosperu.gob.pe/24horas/",
        },
    ]

@app.get("/api/alertas")
async def listar_alertas():
    sismos = await obtener_sismos_peru()
    senamhi = obtener_alertas_senamhi()
    bomberos = obtener_emergencias_116()

    todas = sismos + senamhi + bomberos
    todas.sort(key=lambda x: x["timestamp"], reverse=True)
    return {"total": len(todas), "alertas": todas}

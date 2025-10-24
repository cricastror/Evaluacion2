import requests, sys

GRAPHOPPER_KEY = "c5279fa1-181e-4ad8-a554-9bf5f0bca450"
GEOCODE_URL = "https://graphhopper.com/api/1/geocode"
ROUTE_URL = "https://graphhopper.com/api/1/route"

def geocode(q):
    p = {"q": q, "locale": "es", "limit": 1, "key": GRAPHOPPER_KEY}
    r = requests.get(GEOCODE_URL, params=p, timeout=20)
    if not r.ok: return None
    j = r.json()
    if not j.get("hits"): return None
    h = j["hits"][0]
    return h.get("point", {}).get("lat"), h.get("point", {}).get("lng"), h.get("name")

def ruta(o_lat, o_lng, d_lat, d_lng, profile="car"):
    p = {
        "point": [f"{o_lat},{o_lng}", f"{d_lat},{d_lng}"],
        "profile": profile,
        "locale": "es",
        "instructions": "true",
        "points_encoded": "false",
        "key": GRAPHOPPER_KEY,
    }
    r = requests.get(ROUTE_URL, params=p, timeout=30)
    if not r.ok: return None
    j = r.json()
    if not j.get("paths"): return None
    return j["paths"][0]

def km(m): 
    return round(float(m)/1000.0, 2)

def minutos(ms):
    return round(float(ms)/60000.0, 2)

def main():
    print("=== Planificador de ruta (GraphHopper) ===")
    print('Escribe "s" o "salir" para terminar.\n')
    while True:
        origen = input("Origen: ").strip()
        if origen.lower() in ("s", "salir"): print("Hasta luego."); sys.exit(0)
        destino = input("Destino: ").strip()
        if destino.lower() in ("s", "salir"): print("Hasta luego."); sys.exit(0)

        o = geocode(origen)
        d = geocode(destino)
        if not o:
            print("No se encontró el origen. Intenta con otra dirección.\n"); continue
        if not d:
            print("No se encontró el destino. Intenta con otra dirección.\n"); continue

        o_lat, o_lng, o_name = o
        d_lat, d_lng, d_name = d
        print(f"\nBuscando ruta: {o_name} → {d_name} ...")
        path = ruta(o_lat, o_lng, d_lat, d_lng, profile="car")
        if not path:
            print("No se pudo calcular la ruta. Intenta de nuevo.\n"); continue

        dist_km = km(path.get("distance", 0))
        tiempo_min = minutos(path.get("time", 0))
        print(f"Distancia total: {dist_km:.2f} km")
        print(f"Tiempo estimado: {tiempo_min:.2f} min\n")

        instr = path.get("instructions", [])
        if not instr:
            print("No hay instrucciones disponibles.\n"); continue

        print("== Instrucciones paso a paso ==")
        for i, step in enumerate(instr, 1):
            t = step.get("text", "")
            d_km = km(step.get("distance", 0))
            t_min = minutos(step.get("time", 0))
            print(f"{i:02d}. {t} — {d_km:.2f} km, {t_min:.2f} min")
        print("")
        
if __name__ == "__main__":
    main()



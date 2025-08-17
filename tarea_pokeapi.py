import requests
import time

BASE_URL = "https://pokeapi.co/api/v2"

def fetch(url, retries=3, delay=1):
    for i in range(retries):
        try:
            r = requests.get(url, timeout=10)
            if r.status_code == 200:
                return r.json()
            else:
                print(f"Error {r.status_code} en {url}")
                return None
        except requests.RequestException:
            print(f"Error de red en {url}, reintento {i+1}")
            time.sleep(delay)
    return None

def fuego_en_kanto():
    data = fetch(f"{BASE_URL}/type/fire")
    if not data: return None
    kanto_ids = range(1, 152)
    pokes = [p["pokemon"]["name"] for p in data["pokemon"]]
    count = 0
    for name in pokes:
        info = fetch(f"{BASE_URL}/pokemon/{name}")
        if info and info["id"] in kanto_ids:
            count += 1
    return count

def agua_altura_mayor_10():
    data = fetch(f"{BASE_URL}/type/water")
    if not data: return []
    result = []
    for entry in data["pokemon"]:
        name = entry["pokemon"]["name"]
        info = fetch(f"{BASE_URL}/pokemon/{name}")
        if info and info["height"] > 10:
            result.append(name)
    return result

def cadena_evolutiva(pokemon):
    species = fetch(f"{BASE_URL}/pokemon-species/{pokemon}")
    if not species: return []
    evo_url = species["evolution_chain"]["url"]
    evo_data = fetch(evo_url)
    if not evo_data: return []
    chain = []
    current = evo_data["chain"]
    while current:
        chain.append(current["species"]["name"])
        if current["evolves_to"]:
            current = current["evolves_to"][0]
        else:
            break
    return chain

def electricos_sin_evolucion():
    data = fetch(f"{BASE_URL}/type/electric")
    if not data: return []
    result = []
    for entry in data["pokemon"]:
        name = entry["pokemon"]["name"]
        species = fetch(f"{BASE_URL}/pokemon-species/{name}")
        if species and not species["evolves_from_species"] and not species["evolution_chain"]["url"] == None:
            evo_chain = fetch(species["evolution_chain"]["url"])
            if evo_chain and evo_chain["chain"] and not evo_chain["chain"]["evolves_to"]:
                result.append(name)
    return result

def mayor_ataque_johto():
    max_attack = -1
    max_poke = None
    for i in range(152, 252):
        info = fetch(f"{BASE_URL}/pokemon/{i}")
        if not info: continue
        attack = next(stat["base_stat"] for stat in info["stats"] if stat["stat"]["name"] == "attack")
        if attack > max_attack:
            max_attack = attack
            max_poke = info["name"]
    return max_poke, max_attack

def mas_rapido_no_legendario():
    data = fetch(f"{BASE_URL}/pokemon?limit=1000")
    fastest = None
    max_speed = -1
    for entry in data["results"]:
        name = entry["name"]
        species = fetch(f"{BASE_URL}/pokemon-species/{name}")
        if not species: continue
        if species["is_legendary"] or species["is_mythical"]:
            continue
        poke = fetch(f"{BASE_URL}/pokemon/{name}")
        if not poke: continue
        speed = next(stat["base_stat"] for stat in poke["stats"] if stat["stat"]["name"] == "speed")
        if speed > max_speed:
            max_speed = speed
            fastest = name
    return fastest, max_speed

def habitat_mas_comun_planta():
    data = fetch(f"{BASE_URL}/type/grass")
    if not data: return None
    habitats = {}
    for entry in data["pokemon"]:
        name = entry["pokemon"]["name"]
        species = fetch(f"{BASE_URL}/pokemon-species/{name}")
        if species and species["habitat"]:
            hab = species["habitat"]["name"]
            habitats[hab] = habitats.get(hab, 0) + 1
    if not habitats: return None
    return max(habitats, key=habitats.get)

def pokemon_menor_peso():
    data = fetch(f"{BASE_URL}/pokemon?limit=1000")
    min_weight = 999999
    lightest = None
    for entry in data["results"]:
        info = fetch(entry["url"])
        if not info: continue
        if info["weight"] < min_weight:
            min_weight = info["weight"]
            lightest = info["name"]
    return lightest, min_weight

if __name__ == "__main__":
    print("🔥 Pokémon de tipo fuego en Kanto:", fuego_en_kanto())
    print("💧 Pokémon de tipo agua con altura > 10:", agua_altura_mayor_10())
    print("🌱 Cadena evolutiva de Bulbasaur:", cadena_evolutiva("bulbasaur"))
    print("⚡ Eléctricos sin evolución:", electricos_sin_evolucion())
    print("💪 Mayor ataque en Johto:", mayor_ataque_johto())
    print("🏃 Más rápido no legendario:", mas_rapido_no_legendario())
    print("🌿 Hábitat más común tipo planta:", habitat_mas_comun_planta())
    print("🎈 Pokémon más liviano:", pokemon_menor_peso())
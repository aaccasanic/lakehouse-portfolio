"""Genera clientes.csv y creditos.csv con datos ficticios.

Uso:
    pip install -r requirements.txt
    python generar_datos.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

from faker import Faker

SEMILLA = 42            # misma semilla = mismos datos en cada corrida
N_CLIENTES = 1_000
N_CREDITOS = 2_000
INICIO = date(2026, 1, 1)   # los desembolsos cubren estos 12 meses
FIN = date(2026, 12, 31)
SALIDA = Path(__file__).parent / "datos"

# Pesos supuestos: cámbialos para simular otra cartera.
REGIONES = {"Lima": 50, "Arequipa": 15, "La Libertad": 15, "Piura": 10, "Cusco": 10}
SEGMENTOS = {"Consumo": 60, "Microempresa": 30, "Pequeña empresa": 10}

# Por segmento: producto, monto mínimo, monto máximo, tasa anual mínima y máxima (%)
PRODUCTOS = {
    "Consumo": ("Préstamo personal", 1_000, 20_000, 25, 60),
    "Microempresa": ("Capital de trabajo micro", 1_000, 40_000, 30, 70),
    "Pequeña empresa": ("Capital de trabajo pyme", 20_000, 150_000, 18, 35),
}
PLAZOS = [6, 12, 18, 24]    # meses


def elegir(opciones):
    """Elige una clave del diccionario según su peso."""
    return random.choices(list(opciones), weights=list(opciones.values()))[0]


def fecha_entre(desde, hasta):
    return desde + timedelta(days=random.randint(0, (hasta - desde).days))


def generar_clientes(fake):
    return [
        {
            "cliente_id": f"C{i:05d}",
            "nombre": fake.name(),
            "region": elegir(REGIONES),
            "segmento": elegir(SEGMENTOS),
            "fecha_alta": fecha_entre(date(2022, 1, 1), date(2026, 6, 30)),
        }
        for i in range(1, N_CLIENTES + 1)
    ]


def generar_creditos(clientes):
    creditos = []
    for i in range(1, N_CREDITOS + 1):
        cliente = random.choice(clientes)
        producto, monto_min, monto_max, tasa_min, tasa_max = PRODUCTOS[cliente["segmento"]]
        creditos.append(
            {
                "credito_id": f"CR{i:06d}",
                "cliente_id": cliente["cliente_id"],
                "producto": producto,
                "monto": random.randrange(monto_min, monto_max + 1, 100),
                "tasa_anual_pct": round(random.uniform(tasa_min, tasa_max), 2),
                "plazo_meses": random.choice(PLAZOS),
                # nadie recibe un crédito antes de ser cliente
                "fecha_desembolso": fecha_entre(max(INICIO, cliente["fecha_alta"]), FIN),
            }
        )
    return creditos


def validar(clientes, creditos):
    """Detiene el programa si los datos no cumplen las reglas básicas."""
    altas = {c["cliente_id"]: c["fecha_alta"] for c in clientes}
    if len(altas) != len(clientes):
        raise ValueError("Hay cliente_id repetidos")
    if len({c["credito_id"] for c in creditos}) != len(creditos):
        raise ValueError("Hay credito_id repetidos")
    for c in creditos:
        if c["cliente_id"] not in altas:
            raise ValueError(f"{c['credito_id']} apunta a un cliente que no existe")
        if c["fecha_desembolso"] < altas[c["cliente_id"]]:
            raise ValueError(f"{c['credito_id']} es anterior al alta del cliente")


def guardar(nombre, filas):
    SALIDA.mkdir(exist_ok=True)
    ruta = SALIDA / nombre
    with ruta.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=filas[0].keys())
        escritor.writeheader()
        escritor.writerows(filas)
    print(f"{ruta.name}: {len(filas)} filas")


def main():
    random.seed(SEMILLA)
    Faker.seed(SEMILLA)
    fake = Faker("es_MX")

    clientes = generar_clientes(fake)
    creditos = generar_creditos(clientes)
    validar(clientes, creditos)
    guardar("clientes.csv", clientes)
    guardar("creditos.csv", creditos)


if __name__ == "__main__":
    main()

import random
from datetime import date, timedelta
import pandas as pd

random.seed(42)

locaties = ["Locatie A", "Locatie B", "Locatie C", "Locatie D", "Locatie E"]
zorgtypes = ["Begeleiding", "Dagbesteding", "Behandeling", "Ondersteuning thuis"]

start = date(2025, 1, 1)
rijen = []
for i in range(1, 5001):
    d = start + timedelta(days=random.randint(0, 364))
    rijen.append({
        "afspraak_id": i,
        "datum": d.isoformat(),
        "locatie": random.choice(locaties),
        "type_zorg": random.choice(zorgtypes),
        "duur_minuten": random.choice([30, 45, 60, 90, 120]),
        "medewerker_code": f"M{random.randint(1, 40):03d}",
    })

df = pd.DataFrame(rijen)

#toevoegen van enkele fouten in de dataset
df.loc[df.sample(50, random_state=1).index, "duur_minuten"] = None
df.loc[df.sample(30, random_state=2).index, "duur_minuten"] = -10
df = pd.concat([df, df.sample(40, random_state=3)])  # dubbele rijen

df.to_csv("/home/michelle33/oefenen/project_001/data/afspraken_synthetisch.csv", index=False)
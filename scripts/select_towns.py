"""Refresh the complete 20 km catchment from the official commune API.

No population cutoff. curl uses the host's configured network transport.
Does not generate pages or publish anything.
"""
import json
import math
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def distance_km(a, b):
    lon1, lat1 = map(math.radians, a)
    lon2, lat2 = map(math.radians, b)
    h = math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return 6371 * 2 * math.asin(min(1, math.sqrt(h)))


def main():
    communes = []
    for department in ('77', '91', '93', '94'):
        url = f'https://geo.api.gouv.fr/communes?codeDepartement={department}&fields=nom,code,population,centre,codesPostaux'
        raw = subprocess.check_output(['curl.exe', '--silent', '--show-error', '--fail', '--location', '--max-time', '30', url])
        communes.extend(json.loads(raw))
    centre = next(c for c in communes if c['code'] == '77470')
    selected = []
    for commune in communes:
        distance = distance_km(centre['centre']['coordinates'], commune['centre']['coordinates'])
        if distance <= 20:
            selected.append({**commune, 'distance_km': round(distance, 2)})
    data = {
        'checked_on': date.today().isoformat(),
        'source': 'https://geo.api.gouv.fr/decoupage-administratif/communes',
        'method': 'Toutes les communes dont le centre géographique se trouve à 20 km maximum à vol d’oiseau du centre de Tournan-en-Brie, sans seuil de population. Départements limitrophes vérifiés : 77, 91, 93, 94.',
        'centre': centre,
        'communes': sorted(selected, key=lambda c: c['distance_km']),
    }
    (ROOT/'content/ciblage-tournan-20km.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(f'{len(selected)} communes sélectionnées. Vérifier leurs contenus avant build_town_pages.py.')


if __name__ == '__main__':
    main()

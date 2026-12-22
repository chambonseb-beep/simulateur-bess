#!/usr/bin/env python3
"""Revenu de marché FCR (1 MW, 100 %) des 12 derniers mois complets, calculé comme le tableau de bord « FCR Suisse 1 MW ».

Entrées : exports de la base (un document par ligne, db_list as_file, ou un document par fichier, ArtifactData out_dir) du tableau de bord FCR (db_list ... as_file) :
  - collection months  : {"id": "AAAA-MM", "data": {"AAAA-MM-JJ": {"ch": [6 prix EUR/MW par bloc de 4 h], "fx": EUR→CHF BCE}}}
  - collection history : {"id": "AAAA", "data": {"year": AAAA, "chf": "v1,v2,..." (CHF par jour, 1er janvier en premier)}}
Revenu d'un jour = somme des 6 prix × fx (CHF) ; jours sans prix comptés à 0, comme le tableau de bord.

usage : python3 -I maj_fcr.py SORTIE.json EXPORT1 [EXPORT2 ...] [--today AAAA-MM-JJ]   (fichiers, ou dossiers lus récursivement)
Écrit SORTIE.json : {maj, debut, fin, chf, jours, manquants, mois: {AAAA-MM: CHF}} et l'affiche en une ligne.
"""
import datetime as dt
import json
import sys
from zoneinfo import ZoneInfo


def main():
    args = sys.argv[1:]
    today = None
    if '--today' in args:
        i = args.index('--today')
        today = dt.date.fromisoformat(args[i + 1])
        del args[i:i + 2]
    out, srcs = args[0], args[1:]
    import glob, os
    srcs = [f for x in srcs for f in (sorted(glob.glob(os.path.join(x, '**', '*.json'), recursive=True)) if os.path.isdir(x) else [x])]
    if not srcs:
        sys.exit('aucun export donné')
    today = today or dt.datetime.now(ZoneInfo('Europe/Zurich')).date()

    days = {}   # jour ISO -> CHF ; les mois (prix + cours du jour) priment sur l'historique
    hist = {}
    for path in srcs:
        txt = open(path, encoding='utf-8').read().strip()
        try:
            objs = [json.loads(txt)]                                   # un document par fichier (ArtifactData out_dir)
        except ValueError:
            objs = [json.loads(l) for l in txt.splitlines() if l.strip()]   # un document par ligne (db_list as_file)
        for o in objs:
            if isinstance(o, list):
                o = {'data': o[0]} if o and isinstance(o[0], dict) else {}
            d = o.get('data') if isinstance(o, dict) and isinstance(o.get('data'), dict) else o
            if not isinstance(d, dict):
                continue
            if 'chf' in d and 'year' in d:
                y = int(d['year'])
                for n, v in enumerate(str(d['chf']).split(',')):
                    if v.strip():
                        hist[(dt.date(y, 1, 1) + dt.timedelta(days=n)).isoformat()] = float(v)
                continue
            for k, r in d.items():
                if len(k) == 10 and k[4] == '-' and isinstance(r, dict) and isinstance(r.get('ch'), list) and len(r['ch']) == 6 and r.get('fx'):
                    days[k] = sum(float(x) for x in r['ch']) * float(r['fx'])

    fin = today.replace(day=1)                                     # 1er jour du mois en cours (exclu)
    debut = fin.replace(year=fin.year - 1)                         # 12 mois complets avant
    tot, n, miss, mois = 0.0, 0, 0, {}
    d = debut
    while d < fin:
        k = d.isoformat()
        v = days.get(k, hist.get(k))
        if v is None:
            miss += 1
        else:
            tot += v
            n += 1
            mois[k[:7]] = mois.get(k[:7], 0.0) + v
        d += dt.timedelta(days=1)
    total = (fin - debut).days
    if n < total * 0.9:
        sys.exit(f'trop de jours sans prix : {miss} sur {total} ({debut} – {fin})')
    res = {
        'maj': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'debut': debut.isoformat(),
        'fin': (fin - dt.timedelta(days=1)).isoformat(),
        'chf': round(tot),
        'jours': n,
        'manquants': miss,
        'mois': {m: round(v) for m, v in sorted(mois.items())},
        'source': 'Tableau de bord FCR Suisse 1 MW : prix CH regelleistung.net × cours BCE du jour',
    }
    json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: res[k] for k in ('debut', 'fin', 'chf', 'jours', 'manquants')}, ensure_ascii=False))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Uso: python3 tools/lacune.py AREA   -> elenca le schede dell'area ordinate dalla più incompleta.
       python3 tools/lacune.py --valida -> controlla bandi.json e applica le regole di sicurezza (da lanciare prima del commit).
AREE: nord-ovest nord-est centro sud isole nazionale"""
import json, re, sys, datetime
AREE = {
 'nord-ovest': ['piemonte', "valle d'aosta", 'liguria', 'lombardia'],
 'nord-est': ['veneto', 'trentino', 'alto adige', 'bolzano', 'trento', 'friuli', 'emilia'],
 'centro': ['toscana', 'umbria', 'marche', 'lazio'],
 'sud': ['abruzzo', 'molise', 'campania', 'puglia', 'basilicata', 'calabria'],
 'isole': ['sicilia', 'sardegna'],
}
CAMPI = ['beneficiari', 'requisiti', 'speseAmm', 'modalita', 'contatti', 'dotazione', 'aiuto', 'percentuale', 'importoMax', 'documenti', 'sintesi']
def area_di(b):
    t = (b.get('territorio') or '').lower()
    for a, rr in AREE.items():
        if any(r in t for r in rr): return a
    return 'nazionale'
def punteggio(b):
    m = [c for c in CAMPI if not str(b.get(c) or '').strip()]
    if not (b.get('scadenza') or b.get('scadenzaNota')): m.append('scadenza')
    return m
def carica(): return json.load(open('bandi.json', encoding='utf-8'))
if len(sys.argv) < 2: sys.exit(__doc__)
j = carica(); oggi = datetime.date.today().isoformat()
if sys.argv[1] == '--valida':
    ids = set(); n = 0
    for b in j['bandi']:
        assert re.fullmatch(r'[A-Za-z0-9_-]{1,80}', b['id']), 'id non valido: ' + b['id']
        assert b['id'] not in ids, 'id doppio: ' + b['id']; ids.add(b['id'])
        assert str(b.get('link', '')).startswith('http'), 'link mancante: ' + b['id']
        # sportello senza alcuna data certa: mai "Aperto" per default
        if not b.get('scadenza') and not b.get('statoForzato'):
            b['statoForzato'] = 'Da verificare'; b.setdefault('statoNota', 'Nessuna scadenza certa disponibile: stato da verificare sulla fonte.'); n += 1
    j['verificatoIl'] = oggi
    json.dump(j, open('bandi.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('OK', len(j['bandi']), 'schede;', n, 'messe "Da verificare"'); sys.exit()
a = sys.argv[1]; righe = []
for b in j['bandi']:
    if area_di(b) == a:
        m = punteggio(b); righe.append((len(m), b['id'], b.get('titolo', ''), b.get('scadenza') or '-', ','.join(m)))
for r in sorted(righe, reverse=True): print(f'{r[0]:2d} mancanti | {r[1]} | scad {r[3]} | {r[4]}')
print(len(righe), 'schede in area', a)

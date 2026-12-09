# Villa Cyma – Lot A 01 (Nice Cimiez)

Plan 3D corrigé du RDC (Lot A 01 – 3P) conforme au plan 2D de référence **PV A 01**.

- `plan_3d_corrige.png` : rendu 3D isométrique corrigé
- `plan3d_corrige.py` : script générateur (Python 3 + matplotlib)

Principales corrections : jardin 65 m² déplacé à l'est (côté ascenseur, grillage séparatif,
gabions, caniveau à grille), terrasse 9,50 m² seule à l'ouest du séjour, WC 1,35 m² séparé
de la SDE 3,27 m², surfaces étiquetées (61,46 m² habitables).

Régénérer l'image :
```bash
pip install matplotlib numpy
python plan3d_corrige.py
```

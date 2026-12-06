# Alfred Animations

Animațiile avatarului din distribuția portabilă Alfred, pregătite pentru integrare într-un alt motor. Fișierele PNG din `sprites/` se pot importa direct.

## Redare

Citește dimensiunile, numărul de coloane, viteza și numărul de cadre din `animations.json`. Atlasul începe în stânga sus. Pentru cadrul `i` (de la zero), coloana este `i % columns`, iar rândul este `floor(i / columns)`. Ignoră celulele goale după ultimul cadru. Imaginile folosesc RGBA cu alfa drept (straight alpha).

Rulează `idle` în repaus și `speak` cât timp motorul tău redă vocea. Redă `blink` pentru o clipire și `monocle` pentru gestul cu monoclul, apoi revino la animația anterioară. Toate cadrele au aceeași origine, astfel încât avatarul își păstrează poziția între animații.

## Regenerare opțională

Cu Python 3, rulează `python -m pip install -r requirements.txt`, apoi `python export.py`. Pentru sincronizare proprie cu amplitudinea audio, generatorul acceptă și valori continue pentru deschiderea gurii prin parametrul `jaw` al metodei `ReliefFace.frame`.

# Lillen Escape

Kort animerad film (drygt 13 s) i Blender: katten Lillen (hon) rymmer ut genom fönstret, jagar en fågel och ler mot kameran.

## Så jobbar vi
- Svara på svenska. Användaren är nybörjare i Blender och vill lära sig.
- Ett steg i taget: gör, förklara enkelt (gärna "Prova själv"), vänta på OK före nästa steg.
- Fråga före nedladdningar. Använd helst CC0-material.
- En enda scenfil och en enda film: spara över dem. Versionerna finns i git, så skapa inga `v8`-filer. Committa läget före större ändringar.
- Committa och pusha när användaren ber om det. Repot är publikt.

## Filer
- `lillen_escape.blend`: scenen, med ljud.
- `lillen_escape.mp4`: senaste utkastet (960×540, 24 fps, med ljud).
- `lillen_escape_slut.mp4`: slutvideon i Full HD (1920×1080, 32 samples).
- Äldre versioner (`v1`, `v5` före miljön, `v6` före ljudet, `v7`, utkast 1–4) finns i commit `da7aaff`. Hämta till exempel med `git restore --source=da7aaff -- lillen_escape_v6.blend`.
- `texturer/`, `ljud/`: används av scenen med relativa sökvägar, flytta dem inte. Från Poly Haven och BigSoundBank (CC0). Tapeten är egen.
- `skript/`: hjälpskript för rendering, se nedan.

## Verktyg
- Blender 5.3 styrs via MCP-tillägget (localhost:9876). Blender måste vara öppet.
- `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` för rendering i bakgrunden. ffmpeg finns inte, använd Blender.

## Scenen
- 320 frames, 24 fps, EEVEE. x = höger, y = utåt genom fönstret, z = upp. Brädan z 0.92, gräset z -0.58. Katten tittar mot lokala -Y.
- `Katt` (tom förälder) flyttar hela katten. `Katt_huvudkontroll` styr huvudet, `Katt_skelett` benen (IK, `styr_*` = tassarna).
- `Fonster` (tomt objekt vid gångjärnen) öppnar fönstret. `Fagel` är fågelns förälder.
- Kameror byts av markörer i tidslinjen: `Kamera_1_inne` 1–73, `Kamera_2_tass` 74–121, `Kamera_3_ute` 122–320 (följer `Kamera_3_mal`).
- Samlingen `Hus` (väggar, tak, fasad, möbler, tavla) byggs av `skript/hus.py`. Skriptet tar bort och bygger om hela samlingen, så handgjorda ändringar i den försvinner om det körs.
- `Kamera_1_inne` står inne i rummet, så väggarna skymmer den inte. Fågeln måste synas genom fönstret från den.
- Ögonen: materialet `Katt_ogon_grona`. Användaren vill ha dem tydligt gröna.
- `Himmel_syns` (HDRI) är bara det man ser. Ljuset kommer från `Himmel_ljus`, `Sol` och `Varm_lampa`.

| Frame | Händelse |
|---|---|
| 1–48 | Sitter, får syn på fågeln |
| 48–77 | Reser sig, går till springan |
| 77–120 | Puttar upp fönstret (82, 94, 105), pressar sig ut |
| 120–144 | Hoppar, fågeln lyfter |
| 144–165 | Landar |
| 168–240 | Tittar efter fågeln, vänder sig, ler (leendet klart vid 234) |
| 234–270 | Kameran zoomar in på leendet, långsam blinkning 252–267, huvudet på sned |
| 268–299 | Jamar: `Katt_mun_oppen` (med `Katt_tunga`) öppnas via skala |
| 300–320 | Ler igen |

Ljud (videoredigeraren): fåglar 1–320, gnissel 83/95/106, vingslag 122, duns 144, mjau 263–298 (starkast 272).

## Fallgropar
- `content_start` på en ljudremsa flyttar även dess volymnycklar. Flytta dem inte en gång till.
- Ändrade nyckelbilder kan påverka kurvan flera nycklar bakåt: rendera om från föregående nyckel.
- Ändras filmens längd: uppdatera 320 i `skript/ihop.py`.
- `Grasstran_*` ska ha skuggor avstängda (`visible_shadow = False`), annars fylls skuggbufferten och renderingen kraschar.
- Rendera med en process i taget: två samtidigt kraschade.
- Blender 5: fcurves nås via `action.layers[].strips[].channelbags[].fcurves`.
- Markörernas kameror går före `scene.camera` vid rendering.

## Rendera ett utkast
Skripten använder aktuell mapp, så kör dem från en tillfällig mapp med en undermapp `bilder3`:
1. `blender -b <kopia av scenen>.blend -P del.py -- 1 120`, sedan `-- 121 320` (bilder; hoppar över de som redan finns, så töm `bilder3` om scenen ändrats)
2. `blender -b <kopia av scenen>.blend -P mix.py` (ljudmix `mix4.wav`)
3. `blender -b --factory-startup -P ihop.py` (ger `lillen_escape.mp4` i aktuell mapp; kontrollera den och kopiera sedan till projektmappen)

Full HD: ändra i kopior av `del.py` och `ihop.py` till 1920×1080 och 32 samples. Cirka 3 s per bild, så kör i bakgrunden.

## Idéer kvar
- Få användarens OK på ljudet (det är mätt, men Claude kan inte höra det).
- Byta mjauet mot en inspelning av riktiga Lillen.
- Mjukare rygg (kroppen är stel), tassar som glider mindre när hon vänder sig.

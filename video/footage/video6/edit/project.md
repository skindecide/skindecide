## Session 1 — 2026-11-29

**Bron:** 7:30 4K60 HEVC (staand) via Google Drive, 4.9 GB. Pincurls al in (geen sjaal), oogpatches, geen airwrap.
**Strategy:** "je kent de formule" (gebruiker) = blowout of the day-recept van video5 v6: titel "blowout|of the day" (serif stil + butter yellow glitch, 5 cycli, gap 115), ~20s stil, bewegend rondje (voor→zij→achter), mooie krullen + bovenkant, volume, gecentreerde achterkant, eindshot met haar af. Geen sjaal → opening = rustige voorkant; geen airwrap → overgeslagen.
**Decisions:** zie `edl.json`/`cut.py` (15 shots, 18.7s). Opening 0.0–0.9 vervangen door 5.6–6.5 (eerst zwaaiende handen door titel + kin te laag). Krul-drops via OpenCV-bewegingspieken + visuele check. Kleurcheck muur: 75.2/71.7/62.0 vs 74.9/71.4/61.7.
**Outstanding:** feedback op v1.

## Session 1b — 2026-11-29 (v2)

**Feedback:** eerste shot raar bewegen; 1 draaishot erbij; krul-shots moeten het vallen tonen, niet alleen pin eruit; shot op 0:10 (zwiep, te dicht bij camera) random; 2e achterkant-shot weg; mooier eindshot.
**Decisions:** opening 21.8–22.7 (rustig voor). Rondje + 4.3–4.6 (andere zijkant). Krul-drops in 4K bekeken: 53.0–54.3 en 104.1–105.5 tonen pin eruit + krul valt; 59.6 en 69.3 eruit (er valt niets). Bovenkant: 112.2, 126.2, 134.4. Zwiep 169.6 vervangen door volume 176.0–177.4 (normale afstand). Achterkant 315 eruit. Eindshot 348.0–350.4 (haar af, hoofd kantelen, lach). 15.7s.
**Les:** pincurls in deze opname vallen plat; drops pas kiezen na check op 4K-beeld van het vallen zelf.
**Outstanding:** feedback op v2.

## Session 1c — 2026-11-29 (v3)

**Feedback:** draaishot waarin ze naar links kijkt is weer ongemakkelijk.
**Decisions:** 4.3–4.6 eruit; rondje voor → zij → achter. 15.4s.
**Les (2e keer):** in het rondje géén zijkant/profiel waarin ze naar links kijkt.

## Session 1d — 2026-11-29 (v3 HQ)

**Feedback:** kwaliteit beter/scherper.
**Decisions:** geen verscherping (beeldregel). Tussenclips nu lanczos+accurate_rnd+full_chroma_int, CRF 10 slow; eindrender CRF 16 slow. Gemeten (Laplacian-variantie gezicht/haar, frame 349s): origineel 62.3, v3 (CRF20) 23.8, HQ CRF14 66.5 (182 MB), HQ CRF16 59.0 (126 MB) → CRF16 gekozen en standaard gemaakt.

## Session 1e — 2026-11-29 (v4)

**Feedback:** betere openingsshot.
**Decisions:** opening 0.0–0.7 (dichtbij, lach, pincurls groot, vóór de handen in beeld komen). Titel lager (--title-y 1190) omdat ze dichter bij de camera staat; titel 0–1.4s. HQ-pijplijn (CRF10 tussenclips, CRF16 slow eind). 15.2s, 123 MB.
**Outstanding:** feedback op v4.

## Definitief — 2026-11-29

Gebruiker kon de 123 MB-versie niet downloaden via de chat. Varianten gemeten (detail t.o.v. lossless 1080p van bron): 60fps CRF19 58 MB 66%, 60fps CRF21 31 MB 38%, 30fps CRF16 102 MB 106%, 30fps CRF17 88 MB 98%, **30fps CRF19 61 MB 87% → definitief** (`exports/blowout-of-the-day-2-DEFINITIEF.mp4`).
**Les:** voor aflevering via de chat ~60 MB aanhouden; 30fps geeft bij die grootte veel meer detail dan 60fps.

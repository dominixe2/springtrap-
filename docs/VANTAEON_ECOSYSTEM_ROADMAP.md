# VANTAEON — společná roadmapa a vážený checklist

**Verze:** 0.1  
**Audit:** 2026-12-04  
**Pravidlo:** body se připisují pouze za existující zdrojový kód a doložené testy. Návrhy, README sliby a neotestované fyzické platformy nejsou hotové. Hodnocení je stav vývojových větví, nikoli tvrzení o vydaném produktu.

## Souhrn

| Oblast | Vážené dokončení | Výpočet |
|---|---:|---|
| VANTAEON OS | **35 %** | 25 + 10 z 100 |
| Micro Helper | **27 %** | 10 + 5 + 4 + 5 + 2 + 0,75 = 26,75 % |
| JARVIS | **46 %** | 15 + 12 + 9 + 7,5 + 2 = 45,5 % |
| Integrace | **38 %** | 20 + 17,5 = 37,5 % |

Předchozí reporty nepoužívaly stejný čtyřdílný vážený model, proto nelze poctivě uvést srovnatelnou změnu v procentních bodech. Toto je první společná výchozí základna.

## A. VANTAEON OS — 35 %

| Akceptační kritérium | Váha | Stav / uznaný podíl | Důkaz |
|---|---:|---|---|
| UEFI image a úspěšný QEMU/OVMF boot se sériovým důkazem | 40 | chybí / 0 | QEMU, OVMF a Limine boot image nejsou v běhovém prostředí dostupné |
| Freestanding x86_64 ELF kernel a Limine request sekce | 25 | hotovo / 25 | OS-01 rozšíření; make check, readelf ELF64/EXEC a .limine_requests PASS |
| COM1 diagnostika | 10 | hotovo / 10 | src/arch/x86_64/serial.c; kernel entry zapisuje boot banner |
| Správa paměti, přerušení, plánovač a syscall hranice | 15 | chybí / 0 | zatím není implementováno |
| Framebuffer, vstup, filesystem, síť a systémové služby | 10 | chybí / 0 | zatím není implementováno |

**Skutečný posun:** původní OS-01 objektový základ byl rozšířen na linkovatelný Limine-aware ELF kernel. Nejde zatím o bootovatelný obraz ani o spuštěný OS.

## B. Micro Helper — 27 %

| Akceptační kritérium | Váha | Stav / uznaný podíl | Důkaz |
|---|---:|---|---|
| Responzivní aplikace, chat, historie a nastavení | 20 | částečně / 10 | src/micro_helper/api.py, PWA statické soubory a existující API testy; aktuální závislostní regresi řeší PR #76 |
| Český text a browser hlas | 10 | částečně / 5 | hosted/local UI a existující voice scénáře; fyzické Android/Windows ověření chybí |
| Modulární AI providery a lokální fallback | 10 | částečně / 4 | provider adaptery v src/micro_helper/providers.py; limity a fallbacky vyžadují plný průchod |
| Paměť, historie, zálohy, šifrování a autentizace | 25 | částečně / 5 | SQLite a zálohování v API; šifrovaný offline vault a auth stack jsou stále otevřené PR |
| Nástroje, centrální trust policy a audit | 20 | částečně / 2 | část tool gateway existuje, issue #26 eviduje obcházející REST mutace |
| Párování a skutečná Android/Windows akceptace | 15 | částečně / 0,75 | dílčí pairing/companion práce; fyzické testy NOT RUN |

**Aktuální oprava:** PR #76 vypíná nevyužitou FastAPI telemetry větev, která s nově rozřešeným OpenTelemetry API rozbíjela requesty v testech. Python a browser CI na head PR #76 jsou PASS.

## C. JARVIS — 46 %

| Akceptační kritérium | Váha | Stav / uznaný podíl | Důkaz |
|---|---:|---|---|
| Holografické React/Three.js UI | 20 | částečně / 15 | src/App.tsx, src/scene/*, src/ui/* |
| Hlasová smyčka, wake word a přerušení řeči | 20 | částečně / 12 | src/lib/voice.ts, src/lib/audio.ts, src/lib/vad.ts; aktuální fyzické acceptance NOT RUN |
| Provider adaptéry | 15 | částečně / 9 | src/lib/brain.ts, src/lib/gemini.ts, src/lib/anthropic.ts |
| Lokální bridge a bezpečnostní omezení | 25 | částečně / 7,5 | bridge/server.mjs; PR #13–#15 jsou otevřené a nesloučené |
| Aktuální build, testy, lint a platformní release | 20 | částečně / 2 | workflow existuje, ale poslední dostupný úspěšný běh je 2026-10-22 a necílí na nové PR heads |

**Nový posun:** PR #16 přidává samostatný Ed25519 verifier pro VANTAEON action envelope a devět regresních testů. Izolovaný Node test běh 9/9 PASS; plný JARVIS CI/build NOT RUN.

## D. Integrace — 38 %

| Akceptační kritérium | Váha | Stav / uznaný podíl | Důkaz |
|---|---:|---|---|
| Verzionovaný společný action-envelope kontrakt | 20 | hotovo / 20 | Micro Helper PR #75: contracts/v1/action-envelope.schema.json a bezpečnostní invariants |
| JARVIS ověření podpisu, audience, digestu a nonce | 25 | částečně / 17,5 | JARVIS PR #16; devět izolovaných Node testů PASS; bez plného CI |
| Ověření a autorizace v živých bridge/API route | 25 | chybí / 0 | verifier zatím není připojen do live bridge; policy se musí vyhodnocovat na příjemci |
| Párování zařízení, správa klíčů a odvolání relace | 20 | chybí / 0 | registry, durable storage a revocation flow nejsou implementovány |
| Cross-language test vectors a OS consumer | 10 | chybí / 0 | OS zatím kontrakt nekonzumuje |

## Známé blokéry

- QEMU, OVMF a Limine bootloader nejsou v aktuálním běhovém prostředí dostupné.
- VANTAEON OS nemá vlastní GitHub repository. Vlastníkem současného zdrojového základu je archiv os01-foundation.zip; repozitáře vlastníka byly prohledány a nebyl nalezen VANTAEON repo. WORLDASCENT je samostatný herní projekt a nesmí být zaměněn za OS.
- JARVIS PR #13–#15 jsou otevřené; #15 nemá aktuální plný test run. PR #16 zatím nemá nový GitHub Actions běh.
- Micro Helper PR #75 je navázán na PR #76; jeho starší neúspěšné běhy vznikly před opravou FastAPI telemetry a před změnou base branch.
- Android, Windows, hodinky a chytrá domácnost nebyly v tomto běhu fyzicky ověřeny.

## Další vývojové brány

1. **OS:** pinout ověřeného Limine release, EFI image builder, OVMF boot test a COM1 assertion.
2. **Micro Helper:** centralizovat všechny REST mutace přes Adaptive Trust Engine; zachovat fail-closed guest/private data.
3. **JARVIS:** připojit verifier až po doplnění durable atomic nonce store a paired public-key registry; zachovat read-only default.
4. **Integrace:** RFC 8785 cross-language test vectors, revocation flow a kontraktní testy mezi Python, Node a budoucím OS service klientem.

## Evidence a související změny

- Micro Helper PR #75 — shared contract v1.
- Micro Helper PR #76 — FastAPI telemetry regression fix; CI PASS.
- JARVIS PR #16 — signed envelope verifier; isolated tests 7/7 PASS.
- OS-01 archive — source extension and linked ELF kernel, local make check PASS.

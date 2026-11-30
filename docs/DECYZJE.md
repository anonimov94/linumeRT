# Dziennik decyzji linumeRT

## SKIN-00 — 2026-10-23 · Model-Author: Codex · PROPOZYCJA

Nowe wytyczne właściciela: cztery niezależne kompozycje GUI, osobno paleta i język.
Audyt: `design/SKIN_AUDIT.md`; źródło: `design/SKIN_SYSTEM_ROADMAP.md`.
Prototyp pozostaje w PyQt5/QtVCP, bez zmiany sterowania, HAL i limitu 30 FPS.
Zastąpienie dotychczasowej kompozycji i rozszerzenie systemu tokenów wymagają
przeglądu przed integracją; nie zmieniamy teraz zamrożonego kontraktu.
Późniejsze polecenie właściciela 2026-10-23 wznowiło scalanie ukończonych etapów po zielonym CI.

Ten plik ma pierwszeństwo przed promptami sesji. Wymagania techniczne: `docs/wymagania/`.
Format: decyzja · uzasadnienie · status (PRZYJĘTA / PROPOZYCJA / ODRZUCONA / ZASTĄPIONA).

Spis: [wersja 2 (D01–D23)](#wersja-2--2026-10-17-qtdragon-wirtualna-maszyna-wytyczne-ip) ·
[do dyskusji](#do-dyskusji-nie-blokują-pracy) · [zastąpione z wersji 1](#zastąpione-z-wersji-1-2026-10-17-rano) ·
[decyzje właściciela o procesie i kierunku (D24–D34)](#decyzje-właściciela-o-procesie-i-kierunku-d24d35) ·
[decyzje techniczne sesji](#decyzje-techniczne-sesji-według-numeru-sesji).

## Wersja 2 — 2026-10-17 (QtDragon, wirtualna maszyna, wytyczne IP)

| # | Decyzja | Uzasadnienie | Status |
|---|---|---|---|
| D01 | LinuxCNC jest jedynym interpreterem i planerem ruchu. linumeRT to ekran + rdzeń narzędzi nad LinuxCNC. | Własny planer to lata pracy. | PRZYJĘTA |
| D02 | Ekran operatora na bazie **QtDragon** (QtVCP, PyQt5 przez qtpy). Kopia `qtvcp copy` w `screens/linumert/`, rozszerzenia przez handler-patch, `UPSTREAM.md` z commitem źródłowym. | Dojrzały, sprawdzony na maszynach ekran z sondowaniem, zmianą narzędzia, 5 osiami; zalecany na forum LinuxCNC. | PRZYJĘTA (zastępuje web-first z v1) |
| D03 | Klient webowy operatora odłożony na kolejne półrocze (zdalny podgląd / tablet). pygame i QtPyVCP odrzucone. | Jeden ekran naraz; skupienie na wartości. | PRZYJĘTA |
| D04 | EtherCAT: IgH + linuxcnc-ethercat (lcec) ≥ 1.15 z CiA 402. Bez własnego sterownika EtherCAT. | Gotowe, działa z Leadshine i Rtelligent. | PRZYJĘTA |
| D05 | Kontrakt sygnałów HAL `linumert.jN.*` / `linumert.spindle.*` / `linumert.io.*` — ten sam dla sim, Plant (lrt_net), step/dir i EtherCAT. Zmiana napędu = zmiana tylko plików `net`. | Prototyp testowany na Plant przechodzi na sprzęt bez zmian w ekranie. | PRZYJĘTA |
| D06 | RS485 tylko dla wrzeciona i I/O (hy_vfd, mb2hal). | Modbus nie jest deterministyczny. | PRZYJĘTA |
| D07 | Napędy: EtherCAT CiA 402 (CSP), step/dir (Mesa, parport z ostrzeżeniem), sim, Plant. | Sprzęt hobbystów + testy. | PRZYJĘTA |
| D08 | 3 osie jako pierwsze; 4/5 osi przez kinematyki LinuxCNC i przykłady QtDragon xyzac; symulacja 4/5 osi tylko ścieżka. | Realny zakres. | PRZYJĘTA |
| D09 | Symulacja: ścieżka, czas, mapa wysokości 2.5D (3 osie), reguły K-301/302/303/310/320/321. | Własny silnik 5 osi to rok pracy. | PRZYJĘTA |
| D10 | Widok 3D symulacji: pyqtgraph.opengl w procesie UI, dane z procesu symulacji; ścieżka na żywo — grafika QtVCP. | Spójność z Qt. | PRZYJĘTA (zastępuje three.js) |
| D11 | Wtyczki społeczności deklaratywne (plugin.toml + szablon); Python tylko dla Zaufanych. | Bezpieczeństwo. | PRZYJĘTA |
| D12 | `.lnx` = JSON z wersją schematu; przygotówka w `.lnx` i jako `;@STOCK` w `.ngc`. | — | PRZYJĘTA |
| D13 | Narzędzia: SQLite jako źródło prawdy; `tool.tbl` eksportowany atomowo. | — | PRZYJĘTA |
| D14 | Licencja: własny kod GPL-2.0-or-later; dystrybucja całości z kodem LinuxCNC/QtDragon na GPL-2.0. Licencja „Paid Reuse Source-Available” z `PythonProjects/LICENSE` **nie ma zastosowania** (niezgodna z GPL). | Ekran pochodny QtDragon musi być GPL. | PRZYJĘTA |
| D15 | Własny system projektowy i słownik; zakaz nazw producentów w UI i marketingu (docs/prawne/WYTYCZNE_IP.md). | Wytyczne IP z 17.10.2026. | PRZYJĘTA |
| D16 | Toczenie poza zakresem (QtDragon_lathe pozostaje dostępny jako ekran LinuxCNC). | Priorytet frezarek. | PRZYJĘTA |
| D17 | Harmonogram: zaplanowane zadanie co 5 h; każde uruchomienie robi jedną sesję lub wznawia przerwaną; blokada `prompts/LOCK`; praca zapisywana krokami na `wip/`. | Wykorzystanie odnawianych limitów konta. | PRZYJĘTA |
| D18 | Testy prototypów na **wirtualnej maszynie Plant** (VM-B) połączonej siecią wewnętrzną z VM-A (LinuxCNC). Protokół LRT-NET (UDP, ramka na cykl servo). Prawdziwy sprzęt — po zakupie. | Brak sprzętu, potrzeba realistycznych testów. | PRZYJĘTA |
| D19 | Model Plant: inercja odbita, krzywa moment–prędkość, tarcie, grawitacja Z, luz, emulacja napędu CiA 402 (CSP, okno błędu nadążania), krokowiec z gubieniem kroków, serwo krokowe z alarmem, krańcówki, bazowanie, sonda, VFD, ATC, pulpit MPG. Parametry zmienne na żywo. | Testy zachowania przy ograniczeniach przyspieszenia i bezwładności. | PRZYJĘTA |
| D20 | Spike budowania LinuxCNC 2.9 (RIP) w środowisku agenta. Jeśli działa — testy integracyjne i zrzuty ekranu w każdej sesji; jeśli nie — testy rdzenia i Plant + test użytkownika w VM. | Agent musi móc sprawdzić swój kod. | PRZYJĘTA — sesja 003: RIP/uspace, sim i QtDragon działają w WSL2 Ubuntu 24.04; testy funkcjonalne non-realtime, raport docs/raporty/SPIKE_LINUXCNC.md |
| D21 | Nazwa projektu: **linumeRT** — dokładnie ta pisownia (małe „linume”, wielkie „RT”). Pakiet Pythona i identyfikatory: `linumert`; sygnały HAL `linumert.*`; repo `anonimov94/linumeRT`. Przed publiczną premierą: wyszukanie w UPRP, EUIPO, WIPO (sesja 080). | Decyzja właściciela 17.10.2026. | PRZYJĘTA |
| D22 | Identyfikacja wizualna v1: `docs/design/marka/` (znak, logotyp, tablica marki), `docs/design/tokens.yaml`, `docs/design/ikony/`, makiety `docs/design/makiety/01–09`. Kompozycja własna: lewa szyna obszarów, górny pasek trybu i stanu, dolny pasek dużych akcji. Stare plansze (v0, układ z kolumną softkeyów) usunięte. | Spójny, własny wygląd zgodny z wytycznymi IP. | PRZYJĘTA |
| D23 | Wirtualna obrabiarka konfigurowalna i biblioteka kopiowalnych napędów wirtualnych zgodnie ze specyfikacją `docs/wymagania/WIRTUALNA_OBRABIARKA.md` (REQ-VD, REQ-VM, REQ-QA). Kamień M1 rozszerzony do 18 sesji (009–026); plan ma 84 sesje. Pokrycie wymagań pilnuje `tools/check_requirements.py` w CI. | Wymaganie właściciela 17.10.2026: testy prototypów na maszynie wirtualnej o konfiguracji odpowiadającej realnym maszynom DIY. | PRZYJĘTA |

## Do dyskusji (nie blokują pracy)
- Koncepcje paneli „APEX” (projekt_hmi 1–6) to inspiracja dla fizycznego pulpitu (MPG, wybór osi, krok, Start/Stop posuwu); nazwa „APEX” nie jest używana.
- Wybór pierwszego napędu testowego (EtherCAT CiA 402) i karty sieciowej.

## Zastąpione z wersji 1 (2026-10-17 rano)
- v1 D02 web-first (FastAPI + Preact) → zastąpione przez D02/D03 v2.
- v1 D10 three.js → zastąpione przez D10 v2.
- v1 D17 3 sesje w tygodniu → zastąpione przez D17 v2.

## Decyzje właściciela o procesie i kierunku (D24–D35)

Współpraca modeli, scalanie, środowisko. Obowiązujące zasady w skrócie: [`WSPOLPRACA_MODELI.md`](WSPOLPRACA_MODELI.md).

- 2026-10-17 · D24 · Na polecenie właściciela Claude i Codex rozwijają projekt naprzemiennie przez PR, z jawnym oznaczeniem modelu i przeglądem drugiego modelu przed scaleniem. Zastępuje automatyczne scalanie z §10 i promptów sesji. Istniejące gałęzie sesji 001/002 są już zawarte w main. Autor: model językowy Codex. · PRZYJĘTA
- 2026-10-17 · D25 · Właściciel polecił kontynuować bez czekania na Claude do odwołania. Codex implementuje, kontroluje diff, uruchamia testy i scala przez PR; późniejszy przegląd Claude nie blokuje pracy. Commit i push po każdym ukończonym kroku. Zastępuje warunek niezależnego przeglądu przed merge z D24. Model-Author: Codex. · PRZYJĘTA
- 2026-10-18 · D26 · Właściciel: oba modele scalają PR do `main` na koniec etapu; `main` bez niedokończonego kodu; PR nie wiszą; podział pracy wg `docs/WSPOLPRACA_MODELI.md` §5 i §7 (Claude: Sonnet 5.5, Codex: astra low).
- 2026-10-18 · D27 · Środowisko testowe sesji 003: Debian 12 bookworm, systemowy Python 3.11, RIP/uspace LinuxCNC 2.9, osobna dystrybucja WSL oraz CI container debian:bookworm. Ubuntu dopuszczone jedynie jako jawna próba LINUMERT_ALLOW_NON_DEBIAN=1. Jądro WSL2 nie jest PREEMPT_RT: czas rzeczywisty i opóźnienia NIEZWERYFIKOWANE, pomiar wymaga VM/sprzętu z jądrem RT. Uściślenie D20 według zlecenia właściciela przekazanego w PR #3. Model-Author: Codex. · PRZYJĘTA
- 2026-10-18 · D28 · Właściciel dopuścił niezależną pracę Claude i Codexa równolegle, z kontrolą zakresów i osobnymi checkoutami/instancjami LinuxCNC. Root nextPROMPT.md jest pierwszym punktem wejścia AI. (Punkt wejścia zastąpiony 2026-10-18 przez `docs/PROMPT_NOWEJ_SESJI.md`; `nextPROMPT.md` usunięty przy integracji.) Zastępuje zakaz równoległości z WSPOLPRACA_MODELI §1–2 w tym zakresie. Model-Author: Codex. · PRZYJĘTA
- 2026-10-18 · D29 · Właściciel polecił Claude rozstrzygnąć zaległe niespójności dokumentów. §10 pkt 3 `CLAUDE.md` („scal do `main`”) zastąpiony odesłaniem do `docs/WSPOLPRACA_MODELI.md` §5 (PR, przegląd drugiego modelu albo autokontrola z adnotacją), zgodnie z akapitem na początku §10 i D25/D26; numeracja D27–D28 zarezerwowana dla PR #3.
- 2026-10-18 · D30 · Właściciel: praca równoległa Claude i Codexa zdarza się rzadko, ale Codex ma dostęp do LinuxCNC, więc wprowadzono blokady zasobów: `tools/lock.py` (pliki `state/locks/<zasób>.lock`, O_EXCL, TTL 2 h, przejęcie przerwanej), zasoby `linuxcnc` i `wsl-build`; zasady w `docs/WSPOLPRACA_MODELI.md` §2a. Blokady nie zastępują tur (§1) ani `prompts/LOCK`.
- 2026-10-18 · D31 · Właściciel: Claude przejmuje zakres Codexa (budowa i testy LinuxCNC, konfiguracje INI/HAL, ekran QtDragon, CI, sesje 003–005, przeglądy wsteczne) i nie czeka na Codexa. Claude pracuje lokalnie na laptopie właściciela (EndeavourOS, podman, Debian 12 w kontenerze: `tools/dev/debian-container.sh`, `tools/dev/linuxcnc-gui.sh`). Scalanie według §5 wariant (b): autokontrola z adnotacją, bez niezależnego przeglądu. Gałąź `codex/sesja-003` i PR #3 zostają nietknięte; z pracy Codexa korzystamy z zachowaniem autorstwa (`Model-Author: Codex` w historii). Gdy Codex wróci, właściciel ustala nowy podział.
- 2026-10-18 · D32 · Właściciel: docelowym kierunkiem ekranu operatora jest HMI według kolejności pracy operatora (`docs/design/HMI_WORKFLOW.md`, z PR #31): globalny pasek stanu, nawigacja Start / Przygotowanie / Program / Produkcja / Ręczne / Diagnostyka, ekrany 0–10, etapy HMI-01…HMI-06 z kryteriami odbioru. Realizuje Codex w wolnej chwili; sesje ekranu z planu (M2, 027–038) mają być z nim zgodne. Nie zmienia D02 (baza QtDragon, handler-patch, `linumert_upstream_handler.py` bez zmian) ani CLAUDE.md §6a: dokument opisuje układ informacji i przepływ pracy, a wygląd wynika z `tokens.yaml`, ikon i makiet; sprzeczność z makietami zgłaszać jako PROPOZYCJA · kierunek rozwoju produktu końcowego · PRZYJĘTA
- 2026-10-18 · D33 · Właściciel: kolejną pracę podzielić na 4 sesje. 022 (panel Plant), 024 (scenariusze, `faults.py`, `check_requirements`) i 025 (VM) idą równolegle w osobnych worktree, z rozłącznymi plikami i blokadą `linuxcnc` w WSL (`tools/dev/wsl-test.sh`); 023 (edytor obrabiarki i przyciski awarii przeniesione z 022) po scaleniu 022 i 024. Zasady: `prompts/START-PODZIAL.md`; w czasie podziału `prompts/LOCK` i linia `Tura:` nie są używane (stan w opisie PR), `NASTEPNA_SESJA.md` zamyka 023 · PRZYJĘTA
- 2026-10-19 · D34 · Właściciel: „dopracuj HMI tak, żebym miał ekran do sterowania, nakładkę na QtDragon; proof of concept działający w GUI, funkcje uzupełniamy potem”. Claude robi HMI-PoC mimo zapisu D32 (etapy HMI prowadzi Codex): nakładka w `linumert_handler.py` + moduły `linumert_shell*.py`, `linumert_upstream_handler.py` bez zmian, QtDragon przeniesiony do obszarów szyny (nie kopiowany), komendy tylko przez ACTION, stan tylko ze STATUS, wygląd z `tokens.yaml` i makiety 01. Etapy HMI-02…06 (Codex albo Claude) rozwijają tę nakładkę zamiast budować drugą · kierunek D32 bez zmian, szybki działający ekran · PRZYJĘTA
- 2026-10-19 · D35 · Właściciel: „całe safety emulowane w symulatorze ma być potwierdzane grzybem w HMI; prawdziwy układ safety maszyny będzie podłączony pod HAL fizycznie, a grzyb z HMI będzie dodatkowym zabezpieczeniem (grzybów nigdy za wiele)”. Realizacja: `config/hal/linumert_hmi_estop.hal` — grzyb HMI (pin `linumert.hmi-estop-ok`) ∧ sygnał życia ekranu (`watchdog`, `linumert.hmi-heartbeat`, limit `[LINUMERT]HMI_HEARTBEAT_TIMEOUT`) szeregowo w łańcuchu E-STOP z zatrzaskiem `estop_latch` (symulator i Plant); przed startem ekranu łańcuch otwarty (fail-safe); reset E-STOP zwolnieniem grzyba lub podwójnym Resetem (D37; przycisk E-STOP QtDragon ukryty, F1 = wciśnięcie; zatrzask potwierdzenia `lrt_hmi_ack` kasowany każdym wejściem w E-STOP, ustawiany tylko impulsem `linumert.hmi-ack` — po przeglądzie Codexa P1; w `--classic` potwierdza żądanie resetu z procesu ekranu — P2); watchdog po zadziałaniu ponownie uzbraja potwierdzenie w HMI; `HMI_ESTOP_BYPASS = 1` wyłącznie w uruchomieniach bez ekranu. Zmiana CLAUDE.md §6 · bezpieczeństwo najważniejsze, HMI może tylko zatrzymać · PRZYJĘTA

- 2026-10-19 · D36 · Właściciel: funkcje operatora pokazujemy od pierwszego kroku w GUI,
  z minimalnym użytecznym działaniem i uczciwym statusem częściowej realizacji. Kolejne porcje
  ulepszają działanie; testujemy drogę przez GUI i pokazujemy efekt. Reguła w CLAUDE.md §11,
  WSPOLPRACA_MODELI §3 oraz SAVOIR_VIVRE_AI.md. Model-Author: Codex. · PRZYJĘTA
- 2026-10-19 · D38 · Właściciel: wycofanie narzędzia i powrót do obróbki — w pauzie przez external offsets HAL, po przerwaniu programu przez prolog generowany przez ekran: zejście po helisie i dojazd łukiem stycznym, wejście na ścieżkę z zakładką przed punktem przerwania (bez naddatku), parametry w ustawieniach maszyny. Opis: `docs/design/WZNOWIENIE.md`. Model-Author: Claude. · PROPOZYCJA
- 2026-10-19 · D39 · Właściciel: obrazy ISO z ręcznego `workflow_dispatch`, spoza tagu `v*`, publikowane jako trwałe wydania testowe (pre-release) `iso-RRRRMMDD-<sha>` (artefakty Actions mają limit 90 dni); budowa z pull requestu służy wyłącznie walidacji i nie publikuje wydania. Model-Author: Claude; doprecyzowanie Codex 2026-10-23. · PRZYJĘTA

## Domknięcie rozpoczętych gałęzi — polecenie właściciela 2026-10-24

Model-Author: Codex. PRZYJĘTA. Bieżący priorytet to ukończenie i scalenie istniejących
prac na gałęziach: edytor (044/047, PR #98), konto Live ISO (077) i stare lokalne historie.
Nie rozpoczynamy tym poleceniem nowych funkcji roadmapy; po zamknięciu wracamy do
kolejności z WSPOLPRACA_MODELI. Poprawki pięciu lokalnych gałęzi mają odpowiedniki
patch-id w main; scalenie ich historii strategią ours zachowuje wszystkie commity
bez przywracania dawnych plików. Dowody: `raporty/ZAMKNIECIE_GALEZI_2026-10-24.md`.
Publikacja wydania ISO, odbiór pulpitu i sprzętu pozostają osobnymi zadaniami.

## Dyscyplina pierwotnego planu — polecenie właściciela 2026-10-24

Model-Author: Codex. PRZYJĘTA. Właściciel polecił zachować audyt odejścia od planu
jako lekcję dla wszystkich następnych sesji AI. Domykamy najwcześniejsze otwarte
kryteria i bramki według M0–M6, z pierwszeństwem niezbędnych napraw i odbioru podstawy.
Rozszerzenia nie zmieniają automatycznie kolejności. Jawne nowe polecenie właściciela
ma pierwszeństwo; zapisujemy wpływ na plan. Nie wycofujemy wykonanych funkcji ani
nie zmieniamy stosu. Jedyna wiążąca reguła procesu: `WSPOLPRACA_MODELI.md`, sekcja
„Lekcja projektu — pilnowanie założeń i kolejności”; statusy w `roadmap/plan.json`.
Prompt startowy wymaga wskazania ID, kryterium/bramki, zależności i małego rezultatu;
zakończenie sesji rozlicza postęp względem tego kryterium i kolejny krok z planu.

## Wspólna roadmapa — polecenie właściciela 2026-10-24

Model-Author: Codex. PRZYJĘTA. Jedyny rejestr statusów, powiązań i pozostałej pracy:
`docs/roadmap/plan.json`. Pierwotne 84 sesje i M0–M6 zachowują numery; późniejsze
HMI, D38, plan 21–27, skórki, ISO i konkursy włączono jako rozszerzenia z sesjami nadrzędnymi.
`prompts/README.md`, `prompts/DONE.md`, `docs/roadmap/PLAN.md` i HTML są generowane;
CI odrzuca rozjazd. 007/048 są częściowe zgodnie z odłożonym zakresem, z zachowaniem
historii. Ukończony wycinek nie zamyka sesji nadrzędnej, bramki ani odbioru sprzętu.
Specyfikacje i REQ nadal określają wymagania; nie zmienia to stosu ani kontraktu safety.
Zasady aktualizacji w `docs/WSPOLPRACA_MODELI.md` i `docs/roadmap/README.md`.

## Decyzje techniczne sesji (według numeru sesji)


Dopisuje agent na końcu sesji, we właściwym miejscu listy:
`- RRRR-MM-DD · sesja NNN · decyzja · uzasadnienie · status`.

- 2026-10-17 · sesja 001 · Trzy pakiety Pythona w jednym repo: `linumert` (core/linumert), `linumert_sim` (simulation/linumert_sim), `linumert_plant` (plant/server/linumert_plant); jeden `pyproject.toml` z jawną listą pakietów i `package-dir` · prefiks `linumert` spójny z D21, a układ katalogów z CLAUDE.md §3 pozostaje bez zmian · PROPOZYCJA
- 2026-10-17 · sesja 001 · Straznik IP (`tests/test_ip_guard.py`) sprawdza nazwy z `docs/prawne/ZAKAZANE_NAZWY.txt` w nazwach plików (poza `docs/prawne/`) i w treści kodu, konfiguracji i UI; `docs/` jest wyłączone z przeszukiwania treści (rzeczowe porównania wg CLAUDE.md §7) · egzekwuje kontrakt bez blokowania dokumentacji · PROPOZYCJA
- 2026-10-17 · sesja 002 · Słowa zakazane (zamienniki) mieszkają w bloku ```zakazane w `docs/SLOWNIK.md` i są egzekwowane testem razem z listą nazw producentów; skanowane: kod, UI, konfiguracja, narzędzia, testy i pliki w korzeniu, wyjątek `docs/` · jedno źródło listy, bez duplikatów w kodzie · PROPOZYCJA
- 2026-10-17 · sesja 002 · Plik graficzny lub font bez wiersza w `docs/PROVENANCE.md` oraz obraz poza `docs/design/`, `screens/`, `fonts/`, `plant/server/` łamie test strażnika IP · wymusza rejestr pochodzenia z CLAUDE.md §7 · PROPOZYCJA
- 2026-10-18 · sesja 003 · Wyjątek lokalizacji zasobu tylko dla docs/raporty/spike_qtdragon.png, wymaganego przez prompt 003; nadal obowiązuje wpis w PROVENANCE. Zrzut upstream służy jako dowód testu, nie wzorzec UI. Model-Author: Codex. · PRZYJĘTA
- 2026-10-18 · sesja 008 · Testy z LinuxCNC startują go przez `tests/rip_support.start_linuxcnc` we własnej grupie procesów i zamykają przez `stop_linuxcnc` (SIGTERM do grupy, `halrun -U`, zabicie resztek po nazwie, usunięcie `/tmp/linuxcnc.lock`); autouse w `conftest.py` sprząta po każdym teście `linuxcnc` · samo `terminate()` skryptu `linuxcnc` nie działa przy zastępczym ekranie (`sleep`), a `linuxcncsvr`/`rtapi_app` mają własne grupy · PRZYJĘTA
- 2026-10-18 · sesja 011 · Model osi Plant (`plant/core/axis.c`): tarcie sprowadzone do wału i działające na obciążenie (w trybie dwuczłonowym silnik nie ma tarcia własnego); luz = dwa ciała połączone sprężyną z tłumieniem poza szczeliną (domyślna sztywność 1000 N·m/rad, ζ = 0,7), a nie zderzenie sztywne; zderzak sztywny = zderzenie niesprężyste, sprężysty = sprężyna z tłumieniem; moment dostępny powyżej ostatniego punktu krzywej = 0 (hamowanie regeneracyjne tą samą krzywą); `ratio > 0` (odwrócenie kierunku robi warstwa wyżej); podkroki ograniczone do 2000 z flagą. Sesja 012 dobuduje napęd CiA 402, który liczy `torque_cmd` · Model-Author: Claude · PROPOZYCJA
- 2026-10-18 · sesja 012 · Napęd Plant (`plant/core/drive.c`): (1) krokowiec bez sprzężenia = moment `A·sin(δ_e)`, 4 pełne kroki na okres elektryczny, poślizg liczony w okresach z histerezą 0,6; (2) `lost_steps` dodatni = wirnik za polem, wielokrotność 4; (3) tłumienie krokowca ograniczone do 20 % amplitudy (inaczej maskuje poślizg), domyślne ζ = 0,2; (4) kody 603Fh i mapowanie na E-4200…E-4208 to nasze, niezweryfikowane z dokumentacją producentów napędów; (5) tryb bazowania (6) odrzucany do sesji 015, obiekty 6098h/6099h/609Ah tylko przechowywane; (6) pomiar z opóźnieniem jednego kroku (kolejność pomiar → sterowanie); (7) `tune_servo` ogranicza pasmo do 0,15/dt · Model-Author: Claude · PROPOZYCJA
- 2026-10-18 · sesja 013 · Biblioteka napędów (`plant/library/drives`): (1) szablon ma wszystkie pola jawne, a zakresy żyją w jednej tabeli `PARAMS` (`drive_template.py`), z której generuje się JSON Schema (test pilnuje zgodności pliku); reguły między polami są w kodzie, nie w schemacie; (2) `live:` to lista ścieżek parametrów zmienianych w locie (nie flaga przy każdym polu), dozwolone tylko: J wirnika, J śruby, masa, tarcie, luz, napięcie, limit momentu; (3) typy REQ-VD-01 → modele C: `servo_csp`, `rotary_geared`, `spindle_vfd` → serwo CSP (wrzeciono to przybliżenie momentowe bez dynamiki falownika), `stepper_open`, `servo_stepper`; (4) luz zmieniany w locie wymaga modelu dwuczłonowego od startu — rdzeń zwraca `LRT_AXIS_ERR_LIVE_MODE`, a `to_c_params()` ustawia sztywność 1000 N·m/rad, gdy `contact_stiffness` = 0; (5) napięcie zasilania działa jako mnożnik krzywej momentu (0,05…2), limit momentu przez obiekt 6072h; (6) dziennik zmian live w C to bufor kołowy 64 wpisów (bez alokacji) z czasem modelu, w Pythonie pełna lista z czasem podanym przez wywołującego (determinizm); (7) CLI jest pod `python -m linumert_plant drive ...` (nazwa pakietu z D z sesji 001), a nie `python -m plant`; (8) `based_on` to tylko ślad pochodzenia, nie dziedziczenie — kopia jest pełnym, niezależnym szablonem; (9) rdzeń C przekazuje szablony do narzędzia `plant/core/tools/check_params.c` zamiast wiązania ctypes (to później) · Model-Author: Claude · PROPOZYCJA
- 2026-10-18 · sesja 013 (dokończenie) · (1) `drives:` w `machine.yaml` używa klucza `id`; `name` z sesji 010 pozostaje aliasem (bez łamania #8); (2) rodzaj mechaniki szablonu musi pasować do miejsca użycia: osie X/Y/Z/U/V/W → `linear`, A/B/C i wrzeciono → `rotary` (sprawdza `linumert_plant.machine_drives`, nie rdzeń `linumert`, żeby rdzeń nie zależał od Plant); (3) zmienia pkt (7) wpisu wyżej: CLI działa jako `python -m plant drive ...` z katalogu głównego (cienka nakładka) oraz `python -m linumert_plant drive ...`; (4) zmienia pkt (5): limit momentu w locie idzie przez `lrt_drive_set_live(LRT_LIVE_TORQUE_LIMIT)` z wpisem do dziennika (zapis 6072h przez mastera nadal przez `od_write`, bez dziennika — to nie zmiana operatora); (5) `lrt_live_param` i dziennik przeniesione do `plant/core/live.h/.c`, wspólne dla osi i napędu; napęd liczy własny czas modelu (`lrt_drive.time`) równy czasowi osi przy wspólnym kroku · Model-Author: Claude · PROPOZYCJA
- 2026-10-18 · sesja 014 · Maszyna Plant (`plant/core/machine.c`, `linumert_plant/build_machine.py`): (1) konfiguracja rdzenia przez klucze `nazwa wartość` (`lrt_machine_cfg_set`) zamiast odwzorowania struktur C w ctypes — jedna, wąska powierzchnia wiązania, ta sama dla przyszłego panelu i plików diagnostycznych; (2) każdy silnik ma własny model `lrt_axis`; oś gantry = średnia dwóch stron, rozjazd = różnica, bez sprzężenia mechanicznego belki (rozjazd rośnie, gdy jedna strona stoi) — alarm to zdarzenie `GANTRY_SKEW`, bez automatycznej awarii napędów (reakcję wybiera master); (3) łańcuch kinematyczny ma dwie gałęzie (`branch: tool|workpiece`, nowe pole schematu); koniec narzędzia = (0, 0, −L) w układzie ostatniego członu gałęzi narzędzia, wynik w układzie detalu = odwrotność transformacji ostatniego członu gałęzi detalu; presety: liniowe osie stołu z wektorem przeciwnym (dodatni ruch = ruch narzędzia względem detalu w plus, jak trivkins), środki obrotu stołów w zerze maszyny; mapowanie na LinuxCNC (`trivkins` XYYZ/XYZ/XYZA, `xyzac-trt-kins`, `xyzbc-trt-kins`) — zgodność znaków obrotu z modułami trt-kins NIEZWERYFIKOWANA (test z LinuxCNC w sesji 018); (4) zderzak: fizyczne `k` [N/m], `c` [N·s/m] z machine.yaml, współczynnik tłumienia liczony z masy odbitej osi; jedna para k/c na oś (różne min/max = jawny błąd budowy); `CRASH_HARDSTOP` tylko przy nowym kontakcie; `drive_fault: true` wstrzykuje awarię HW_LIMIT (E-4207); (5) wejście = 1, gdy obwód zamknięty; NC na wspólnym wejściu szeregowo (AND), NO równolegle (OR), mieszanie = błąd; `debounce_ms` z machine.yaml modeluje drgania styku (losowy stan z ziarnem `machine.seed` przez ten czas po przełączeniu), a nie filtr; histereza zwalnia styk dopiero `hysteresis` za punktem zadziałania; (6) czujnik bazowy własny aktywny po stronie kierunku bazowania (`homing.direction`), wspólny z krańcówką = to samo wejście; (7) E-STOP: `io.estop.action: sto` (domyślnie; trwała awaria STO do zamknięcia pętli i resetu) albo `quick_stop` (Plant zeruje bit quick stop w 6040h); (8) sonda (`probe:`, nowa sekcja): prostopadłościan przygotówki albo płytka, w układzie detalu, długość końcówki live (`lrt_machine_set_tool_length`); (9) indeks: impuls w kroku, w którym wał silnika przechodzi przez wielokrotność 2π, plus okno szerokości `index_width`; bez wejścia cyfrowego w machine.yaml (dostępny przez API, bazowanie: sesja 015); (10) pozycja startowa osi = środek soft limits (losowanie z ziarnem: sesja 015); (11) moduł Pythona leży w `plant/server/linumert_plant/build_machine.py` (pakiet z sesji 001), nie w `plant/server/build_machine.py` jak w prompcie · Model-Author: Claude · PROPOZYCJA
- 2026-10-18 · sesja 015 · Bazowanie po rozruchu (REQ-VM-07): (1) napęd ma rodzaj przetwornika `encoder` (IDEAL = dawny model bez bazowania, INCREMENTAL = 6064h równe 0 po włączeniu, ABSOLUTE = przesunięcie z pliku stanu); `build_machine` daje serwom przyrostowy, metodzie `absolute` absolutny, krokowcom bez sprzężenia brak; krokowiec wpisuje całe okresy elektryczne między polem a wirnikiem do `pos_offset`, więc dla każdego typu „pozycja raportowana = kąt wału − przesunięcie”; (2) utrata baterii działa przy następnym włączeniu (enkoder w pracy zasilany z napędu): pozycja w jednym obrocie i jednorazowa awaria E-4211 (nowy alarm), reset możliwy, pozycja ważna dopiero po ustawieniu bazy; (3) **metoda zderzakowa po stronie LinuxCNC: własny komponent `hal/lrt_hardstop_home.comp`** zamiast łańcucha `comp` + `timedelay`, bo potrzebny jest też zredukowany limit momentu tylko w czasie bazowania (`joint.N.homing`), a jeden komponent jest prostszy do testu (halrun) i tej samej logiki używa atrapa mastera; detekcja: |moment| albo |błąd nadążania| ≥ próg nieprzerwanie przez czas; INI: HOME_SEARCH_VEL i HOME_LATCH_VEL w stronę zderzaka, HOME_IGNORE_LIMITS = YES, próg błędu nadążania poniżej FERROR; (4) `HOME_ABSOLUTE_ENCODER` = 2 (bez ruchu końcowego) dla osi `absolute`, 1 gdy potrzebny dojazd do HOME — wartości z dokumentacji LinuxCNC 2.9 (`docs/src/config/ini-homing.adoc` z budowy RIP); (5) tryb 6 w napędzie: własna interpretacja numerów metod (1/2, 3/5, 17/18, 19/21, 33/34, 35/37 oraz producenta -1/-2 = zderzak), opis w `drive.c`, NIEZWERYFIKOWANE wobec normy; nieobsługiwana metoda = bit 13 bez awarii; (6) start po włączeniu domyślnie losowy w soft limits z ziarna (`start="center"` dla testów kinematyki); (7) gantry z `gantry_square`: czujnik bazy ma kopię na każdym napędzie (`switch.S.drive`), druga strona na wejściu `<nazwa>_2` (schemat machine.yaml bez zmian) · prostota, zgodność z homemod i testowalność bez sprzętu · PROPOZYCJA
- 2026-10-18 · sesja 016 · Serwer LRT-NET (`plant/server/linumert_plant/server.py`): (1) bloki osi ramki = napędy z `drives:` bez wrzeciona, w kolejności pliku (gantry = dwa jointy LinuxCNC); (2) watchdog także w lockstep — luka `time_ns` między ramkami > `watchdog_ms` (w realtime dodatkowo zegar hosta bez ramek); (3) watchdog = nowa awaria napędu `COMM_WATCHDOG` w rdzeniu C (603Fh 8130h, kod CiA 301 „life guard/heartbeat” według powszechnej praktyki, NIEZWERYFIKOWANE z normą) z alarmem E-4003, jednorazowa (kasuje ją fault reset), wyjścia cyfrowe zerowe do fault resetu; (4) wyjątek modelu = stan bezpieczny trwały do restartu Plant (603Fh FF00h); (5) ramka powtórzona dostaje odpowiedź bez kroku modelu; (6) ślad deterministyczny = SHA-256 bajtów odpowiedzi (w realtime pole `jitter_us` zależy od zegara, więc tylko lockstep jest porównywalny); (7) ślad przebiegu CSV albo JSON Lines (bez npz — numpy niepotrzebny serwerowi); (8) wiązanie: istniejące ctypes z sesji 014, bez nowych zależności; (9) zatrzask indeksu enkodera: v1 bez zmian, decyzja o polu w ramce (wersja 2) albo `index-enable` w lrt_net — sesja 017 · prostota, testowalność bez sprzętu, zgodność z docs/PLANT.md §3 · Model-Author: Claude · PROPOZYCJA
- 2026-10-18 · sesja 017 · Komponenty HAL dla Plant (Model-Author: Claude, D31): (1) protokół LRT-NET w nagłówku `hal/lrt_net_proto.h` (statyczne funkcje, bez alokacji), wspólny dla `lrt_net.comp` i testów; zgodność bajt w bajt z `lrtnet.py` sprawdza `tests/test_lrt_net_proto.py` bez LinuxCNC. (2) `lrt_net`: jedna instancja, osie przez `personality`, gniazdo UDP `connect()` + `O_NONBLOCK` otwierane w `EXTRA_SETUP`, w cyklu odbiór wszystkich czekających odpowiedzi (najnowsza wygrywa), potem wysyłka; `time_ns` = suma okresów wątku (lockstep deterministyczny). (3) Własny `lrt_cia402` zamiast `cia402` z linuxcnc-ethercat / `dbraun1981/hal-cia402` (oba GPL-2.0): potrzebne bazowanie w napędzie, zwłoka faultu dla LinuxCNC i zredukowany moment w jednym, małym komponencie bez zależności od lcec; nazwy pinów zbliżone do lcec `cia402`, więc w M5 można go zamienić zmianą `net` (PROPOZYCJA, kod nie kopiowany). (4) Tryb 6060h = 0 (pierwszy cykl, zanim `lrt_cia402` ustawi `mode`) `lrt_net` zastępuje ostatnim poprawnym; Plant ignoruje 0 i odrzuca tryb nieobsługiwany zamiast E-4200 (REQ-QA-03). (5) Zatrzask indeksu enkodera (pkt 9 sesji 016) i limit momentu 6072h nie mieszczą się w ramce v1: `HOME_USE_INDEX` i redukcja momentu w Plant przez LRT-NET czekają na ramkę v2 (PROPOZYCJA: pole `index_count` u16 + `index_pos` i32 w odpowiedzi, `torque_limit` u16 w poleceniu). (6) Kolejność w wątku servo: motion → `lrt-cia402.N` → `lrt-net.0` (świeże polecenie, sprzężenie z poprzedniego cyklu, `reply-age` = 1).
- 2026-10-18 · sesja 019 · Wyrocznia Plant (REQ-VM-06, Model-Author: Claude, D31): (1) w serwerze Plant (`linumert_plant/oracle.py`), po kroku modelu w każdej ramce; (2) pozycja zadana 607Ah przeliczana na fizyczne położenie osi: położenie rzeczywiste + (607Ah − 6064h)/impulsy_na_jednostkę — niezależnie od bazowania i offsetów mastera, tolerancja 1 µm, tylko CSP; (3) strefy zakazane sprawdzane dla końca narzędzia względem stołu (`tool_tip(workpiece=True)`) = współrzędne G53 LinuxCNC (w frezarce ze stołem ruchomym narzędzie w ramie maszyny stoi w XY); strefy przypięte do stołu obrotowego vs ramy przy osiach obrotowych = PROPOZYCJA na M2; (4) zdarzenie przy wejściu w naruszenie (z czasem trwania w ramkach), raport JSON `serve --report`, wynik FAIL przy każdym naruszeniu; (5) uzbrojenie bitem `digital_out` (plant.yaml `oracle.arm_bit`, domyślnie 31; HAL: `motion.is-all-homed` → `lrt-net.0.dout-31`), bo bazowanie LinuxCNC celowo wyjeżdża za soft limits do krańcówki; (6) maszyna referencyjna `mill_servo_table` dostała strefę `magazyn_narzedzi` (róg stołu).
- 2026-10-18 · sesja 020 · Magazyn, pozycje wymiany i kolizje w Plant (REQ-VM-08…10, Model-Author: Claude, D31): (1) modele dyskretne w Pythonie w serwerze Plant (`atc.py`, `collisions.py`), po kroku modelu C; dynamika osi zostaje w C; (2) wspólny układ G53 nosa wrzeciona (jak wyrocznia): pozycje gniazd, czujnika długości, pozycja ręcznej wymiany, bryły nieruchome; bryły `head`/`spindle` względem nosa; wysokość gniazda = `approach_z`; (3) karuzela i parasolowy: wszystkie gniazda podjeżdżają do jednej pozycji wymiany (`base_position`), krok karuzeli na zbocze wyjścia w `index_ms`; (4) schemat: `toolchanger.outputs` (role clamp_release, cover_open, carousel_step, umbrella_in → io.outputs), `index_ms`, `tolerance_mm`; walidacja wyjść i czujników zacisku/osłony; (5) wejścia z modeli Python nadpisują swoje bity w `digital_in` ramki; długość narzędzia we wrzecionie trafia do modelu C (`set_tool_length`), gdy magazyn jest aktywny albo była ręczna wymiana; (6) kolizje: walce o osi Z i prostopadłościany, narzędzie = walec pod nosem; wyjątki: narzędzie–magazyn przy współosiowym gnieździe, narzędzie–czujnik do 1 mm; (7) M6 po stronie LinuxCNC — sesja 066 (bez zmian w HAL tutaj); wejścia magazynu już w ramce LRT-NET v1 (bity io).
- 2026-10-18 · sesja 021 · Wrzeciono VFD w Plant (Model-Author: Claude, D31): (1) model wrzeciona i protokoły w Pythonie (`vfd.py`), poza rdzeniem C — dynamika wrzeciona nie wpływa na osie, a falownik i tak działa poza RT; (2) własny Modbus (RTU hy_vfd + TCP) bez zależności zewnętrznych; (3) hy_vfd na pseudoterminalu z dowiązaniem, między VM `socat`; (4) bez sekcji `vfd` w plant.yaml wrzeciono zadaje `spindle_cmd` LRT-NET (wariant domyślny), z sekcją — wyłącznie falownik; (5) HAL wrzeciona w osobnych plikach `spindle_sim.hal` / `spindle_vfd.hal` wybieranych w INI; (6) at-speed hy_vfd jest bez znaku — przy nawrocie M5 przed M4 · prostota, brak nowych zależności, test z prawdziwym hy_vfd · PROPOZYCJA
- 2026-10-18 · sesja 022 · Panel Plant i pulpit (Model-Author: Claude): (1) panel w procesie Plant, w wątku uvicorn obok pętli UDP; pętla ramek tylko dopisuje próbkę telemetrii (co 5 ms czasu modelu, `deque` pod własną krótką blokadą), panel czyta kopię — bez I/O i serializacji w pętli; (2) pozycje w telemetrii z 607Ah/6064h przeliczone skalą impulsów (to, co widzi master); (3) zmiana live: walidacja `LiveParams`, potem rdzeń C; odrzucenie przez C cofa dziennik; preset = wszystkie zmiany albo żadna; (4) pulpit jako bity `digital_in` ramki v1 (bez zmiany protokołu), mapowanie w `desk:` plant.yaml, kolizja z `io.inputs` = odmowa startu; (5) MPG jako kwadratura A/B, najwyżej jedno zbocze na ramkę (bez gubienia impulsów, ≤ 250 pozycji/s przy 1 kHz), Start/Stop posuwu jako impulsy `pulse_ms`; (6) zależności panelu w grupie `panel`, a `dev` ją zawiera, więc CI i wsl-test instalują je bez zmian w Makefile; (7) uPlot dołączony jako plik (bez CDN), panel działa offline w sieci lrtnet · brak blokowania pętli ramek, determinizm w lockstep, brak zmian protokołu · PROPOZYCJA
- 2026-10-18 · sesja 024 · Scenariusze i awarie (Model-Author: Claude): (1) jedno API awarii `faults.py` nad serwerem (scenariusze, testy, REST panelu); punkty zaczepienia w serwerze: utrata ramek w `handle`, wymuszone wejścia w `_reply`, opóźnienie w pętli UDP; losowanie utraty z ziarnem plant.yaml (determinizm); (2) blokada osi = tarcie statyczne i Coulomba na maksimum przez parametry live (bez zmian w rdzeniu C); (3) atrapa mastera wykonuje podzbiór G-code (G0/G1), więc te same scenariusze działają w CI i z LinuxCNC (`master: both`); (4) w LinuxCNC alarmy napędów z pinów 603Fh (`lrt-net.0.axis.N.error-code`), jak zrobi to ekran; (5) `check_requirements.py`: wymaganie musi mieć pokrycie, gdy którakolwiek jego sesja jest w DONE.md; status MACIERZ przez `--write`; (6) fault napędu usunięty z łańcucha E-STOP konfiguracji linumert_plant_xyz (zakleszczenie resetu po STO), obsługa przez amp-fault-in; (7) raporty HTML bez JS i zasobów zewnętrznych, kolory z tokens.yaml · jedno źródło awarii, determinizm, ta sama definicja scenariusza dla CI i LinuxCNC · PROPOZYCJA
- 2026-10-18 · sesja 023 · Edytor w panelu Plant (Model-Author: Claude): (1) edytor pracuje na pliku `machine.yaml` (jedno źródło prawdy), każdy zapis = pełna walidacja (schemat, spójność REQ-VM-11, napędy z biblioteki, model) i nowa wersja w historii stanu; (2) przeładowanie modelu w działającym serwerze tylko przy napędach bez momentu i tej samej liście napędów LRT-NET (inaczej restart Plant), awarie zdejmowane, statystyki i ślad zostają; (3) widok maszyny w 3D z modelu na polecenie właściciela (makieta 09 była 2D) — własny rzut perspektywiczny na canvas 2D bez bibliotek (bez nowych zależności i licencji), ≤ 30 FPS; (4) przesuwanie magazynu i pozycji wymiany przyciskami z podglądem szkicu przed zapisem · jedno źródło prawdy, brak restartu VM, brak nowych zależności · PROPOZYCJA
- 2026-10-19 · sesja 025 · Maszyny wirtualne (Model-Author: Claude): (1) `tools/vm/vm.conf` jako jedno źródło parametrów VM (bash i PowerShell, test zgodności z `docs/VM.md`); (2) trzy karty w każdej VM: NAT, sieć wewnętrzna `lrtnet` ze stałymi adresami 10.77.0.10/.20, host-only z DHCP dla SSH i panelu; (3) VM-B instalowana nienadzorowanie (`VBoxManage unattended` + własny preseed, hasło tylko w pliku tymczasowym), VM-A ręcznie z obrazu LinuxCNC (brak wsparcia unattended dla obrazu live); (4) Plant w VM-B jako usługa systemd `linumert-plant` (tryb realtime, `Nice=-5`), konfiguracje LinuxCNC dla VM jako kopie `*_vm.ini` obok oryginałów (ścieżki względne bez zmian, ignorowane przez git); (5) falownik między VM: `socat` pty ↔ TCP 47710 ↔ pty, jako usługi; (6) Plant przyjmuje nową sesję mastera, gdy ramka jest starsza po przerwie > `watchdog_ms` czasu hosta (restart LinuxCNC przy działającej usłudze; plik spoza zakresu `server.py`); (7) opóźnienie sieci w testach z przekaźnika UDP zamiast `tc netem` (brak modułu jądra w środowisku agenta) · praca na sprzęcie właściciela bez VirtualBoxa w CI, jedno źródło parametrów · PROPOZYCJA
- 2026-10-18 · sesja 032 · Baza narzędzi: (1) SQLite ze schematem w migracjach (`PRAGMA user_version`), nowsza baza niż program = odmowa otwarcia; (2) geometria typu w JSON w kolumnie `params` (typy różnią się polami), średnica dla LinuxCNC z `params.d`, a bez typu z pola `D`; (3) import `tool.tbl` zachowuje typ i geometrię istniejących narzędzi i aktualizuje tylko pola tabeli (gniazdo, przesunięcia, D, komentarz) — zmiana D w LinuxCNC (G10 L1) trafia do `params.d`; import jest „całość albo nic” i pozwala na zamianę gniazd; (4) `tool.tbl` zawsze w jednostkach maszyny: eksport/import z `units` (mm/inch), w bazie mm — błąd wykryty testem z rs274 (przykładowa konfiguracja sim jest calowa); (5) gniazda 0…99999 (dokumentacja podaje 1000 dla zmieniacza losowego, ale przykładowy `sim.tbl` LinuxCNC ma P99999 i jest wczytywany); (6) komentarz `;` w tool.tbl = opis narzędzia, dlatego opis bez `;` i nowych linii; (7) nowe alarmy P-5201…P-5206 · LinuxCNC jest wyrocznią formatu, baza pozostaje jedynym źródłem prawdy · PROPOZYCJA
- 2026-10-18 · sesja 039 · Programy dialogowe: (1) `.lnx` waliduje Pydantic (jak machine.yaml), a `lnx_schema.json` jest generowany z modelu i pilnowany testem (bez zależności `jsonschema`); (2) `BaseMacroGenerator.validate()` zwraca listę `Issue` (kod P- z katalogu + parametry + pole), a nakładka zgodności z promptu nazywa się `is_valid()` (nie może to być druga metoda `validate`); `generate_ngc()` kompiluje jeden krok; (3) kompilator używa dokładnie wersji generatora zapisanej w kroku — nigdy „najnowszej” — więc wynik się nie zmienia po aktualizacji; brak wersji = P-5011; (4) kompilator dopisuje tylko komentarze, `;@STOCK`, `G21`/`G20` i `M2`; reszta nagłówka (G90, G17, G40, G49, G80…) to generator „nagłówek” z sesji 040; (5) wynik generatora jest sprawdzany: M98/M99 (projekt używa `o<nazwa> call`, choć LinuxCNC 2.9 je zna), M2/M30, nowe linie i niezamknięte komentarze → P-5013; (6) nowe alarmy P-5011…P-5015; (7) test `rs274` z LinuxCNC 2.9 (marker `linuxcnc`) sprawdza pliki golden w prawdziwym interpreterze; rs274 zawsze kończy się kodem 0, więc błędy rozpoznajemy po liniach spoza menu i wywołań kanonicznych · determinizm, jedno źródło prawdy, brak nowych zależności · PROPOZYCJA
- 2026-10-18 · sesja 044 · Lekser G-code: (1) własna implementacja z opisu języka LinuxCNC 2.9 (bez kodu interpretera), spacje poza komentarzami pomijane jak w rs274ngc, kolumny liczone w oryginalnej linii; (2) tylko składnia i parowanie słów O w całym pliku — semantykę (grupy modalne, posuw, słowo E) zostawiamy interpreterowi LinuxCNC (`linuxcnc_check.py`, `rs274` w osobnym procesie z limitem czasu); (3) lekser jest celowo surowszy niż rs274 tam, gdzie rs274 przyjmuje błędny program albo się zawiesza (puste `#<>`, samotne `oN`, niezamknięty blok O, różne etykiety while/endwhile) — oznaczone `strict` w próbkach; (4) E jest literą słowa (LinuxCNC 2.9); P-5103 tylko dla znaków spoza alfabetu słów; (5) zgodność werdyktów z rs274 pilnuje test z markerem `linuxcnc` na 44 próbkach · zgodność z prawdziwym interpreterem, bez nowych zależności · PROPOZYCJA

- 2026-10-19 · D37 · Obsługa operatora: trzy alarmy u góry, Reset pojedynczy/podwójny, specjalista JOG ≤100 mm/s z zachowaniem fizycznego safety, edycja 0,0001 mm, pełne sterowanie w symulacji i reset bliźniaka. Kontrakt: `OBSLUGA_OPERATORA.md`; obowiązuje dalsze prace HMI. Model-Author: Codex. · PRZYJĘTA

## 2026-10-20 — PC w torze zezwolenia, diagnostyczna symulacja

- Właściciel: PC ma być w ciągu zezwolenia na ruch; usunąć safety z symulacji. PRZYJĘTA.
- Realizacja etapu 1: proces materiału/kolizji tylko odczytuje LinuxCNC i raportuje zdarzenia;
  bez komend E-STOP/reset/STO. Zastępuje tę część D35/D37. Zakres Plant do doprecyzowania.
- Niezależny nadzór sygnału PC ma odbierać zgodę; PC nie omija fizycznego safety i nie resetuje
  jego urządzeń. Dobór architektury i poziomu bezpieczeństwa wymaga oceny ryzyka maszyny.
- Audyt i dalsze kroki: [bezpieczenstwo/README.md](bezpieczenstwo/README.md).
  Model-Author: Codex. NIEZWERYFIKOWANE NA SPRZĘCIE.


## SKIN-01 — renderer prototypowy · 2026-10-23 · Codex · PROPOZYCJA

Osobny podgląd pyqtgraph/OpenGL z buforem głębokości bada artefakty QPainter i winding geometrii poza aktualnym ekranem. Bez integracji komend/statusu CNC, bez zmiany kontraktu produkcyjnego QtVCP ani licencji. Szczegóły: `docs/design/SKIN_01_RENDERER.md`. Do niezależnej oceny przed wyborem renderera produkcyjnego.

## Podgląd skórek — 2026-10-23 · Model-Author: Codex
Osobny host offline odwzorowuje układy dostarczonych makiet. Nie zmienia stosu
produkcyjnego ani właściciela komend QtVCP. Współdzielone konteksty Qt są wymagane
przy wielokrotnym montażu paneli GL; odbiór sprawdza też cały złożony obraz okna.
Pełna zgodność graficzna i SKIN-02…06 pozostają otwarte (PR #89).

## Konkurs 04 — monitor NML · 2026-10-23 · Codex · PROPOZYCJA

Pierwszy pionowy wycinek integracji skórek to osobny monitor tylko do odczytu,
nie nowy właściciel ACTION/HAL ani zamiennik produkcyjnego ekranu. Odczyt NML
w jednorazowych procesach izoluje błąd pierwszego tool mmap i restart LinuxCNC.
Snapshot nie potwierdza świeżości producenta NML 2.9, nie dopuszcza ruchu ani
przełączenia HMI; przyszły host QtVCP musi rozwiązać te warunki osobno.
Raport: `../raporty/04.md`. Bez scalania przed wspólną oceną konkursu.

- 2026-10-23 · konkurs 01 · Granica kontroli deployment to proces przed exec LinuxCNC,
  nie handler QtVCP (inicjalizowany po HAL). Główny starter korzysta z bramki i oczekuje
  profilu sim/plant; hardware wymaga deklaracji i ograniczonego audytu wszystkich plików HAL.
  Bezpośredni LinuxCNC/launchery dev i przyszły eksport pozostają poza zakresem;
  kontrola nie potwierdza fizycznego sprzętu. Raport: `prompts/konkurs-2026-10/raporty/01.md`.
  Nie scalać PR #93 przed oceną konkursu (bieżące polecenie właściciela).
  Model-Author: Codex · implementacja do oceny, NIEZWERYFIKOWANE NA SPRZĘCIE.

- 2026-10-24 · ORIGIN-WIZARD · Jawne polecenie właściciela: kreator wyboru punktu zera na
  przygotówce (jak w programach CAM) wyprzedza kolejność M2/G2. Powód: potrzebny do
  rzetelnej pracy w symulatorze (G54 bez ręcznego liczenia). Wpływ na wcześniejsze bramki:
  brak, kreator tylko wypełnia formularz „Zero detalu”; zapis G5x pozostaje osobnym,
  bramkowanym przyciskiem. Rozszerza 033/054, nie zamyka ich.
  Model-Author: Claude · NIEZWERYFIKOWANE NA SPRZĘCIE.

## Classic × Neon — renderer ścieżki QPainter · 2026-10-24 · Claude · PROPOZYCJA

Na polecenie właściciela skórka Classic Digital rysuje role `toolpath` (zbliżenie na detal) i
`machine` (cała maszyna) szybkim rendererem QPainter (`linumert_neon_view.py`): tylko linie i
półprzezroczyste bryły szkieletowe, bez trójkątów i sortowania głębią, ścieżka partiami po klasie
koloru, ≤ 30 Hz. Obie ramki mają wspólną scenę: pierwsze i ostatnie N punktów programu wyróżnione
(lime/magenta), następny punkt — żółty celownik z DTG. Bez nowych zależności; HTML/WebEngine
odrzucony (zmiana stosu, osobny proces Chromium obok sygnału życia D35). Piąty motyw `neon-punk`
i role ścieżki dopisane do `tokens.yaml` (`motywy`) jako PROPOZYCJA odstępstwa od jednej palety
z §6a. Ścieżka z interpretera LinuxCNC (`gcode.parse` → `PreviewCanon`), nie z własnego parsera.
Etap 1 = program demo offline; śledzenie `stat.motion_line`/pozycji w monitorze NML jest
przygotowane w modelu (`Toolpath.locate`, `PathScene.follow`), ale niepodłączone.
NIEZWERYFIKOWANE NA SPRZĘCIE. Do oceny Codex.

## Classic × Neon — sposoby renderowania · 2026-10-24 · Claude · PROPOZYCJA

Na polecenie właściciela operator ustawia sposób renderowania osobno dla detalu i maszyny (⚙ w rogu
widoku; zapis w profilu QSettings `linumeRT/podglad-neon`): presety Ekonomiczny / Zrównoważony /
Wysoki oraz styl linie/cieniowany, cienie rzucane, poświata, materiał, wygładzanie, limit 15/20/30 FPS
i automatyczna jakość. Nadal QPainter, bez nowych zależności i bez z-bufora: cieniowanie Lamberta per
ściana z odrzucaniem ścian tylnych, cienie jako rzut na płaszczyznę, materiał z `StockMap`
wypiekany do warstw tekstur na swoich Z (≤ 10 Hz, skrawanie porcjami czasu), tło i ścieżka w
warstwach wypiekanych i przesuwanych, wykonane ruchy dorysowywane przyrostowo, poświata i ślad
freza w połowie rozdzielczości, następny komplet warstw wypiekany strumieniowo, regulator jakości
z histerezą (bez klatek jednorazowego wypiekania), 10 Hz w bezczynności. Pomiar (WSL, raster
offscreen, 700×640, ruch 3 mm/klatkę): detal mediana 2,9 / 6,5 / 6,8 ms, maks. ≤ 20 ms;
maszyna 3,0–3,8 ms. Poglądowe, nie model kolizji. NIEZWERYFIKOWANE NA SPRZĘCIE. Do oceny Codex.

## Plant: cel CSP interpolowany w podkrokach, domyślnie 4 podkroki · 2026-10-24 · Claude · PROPOZYCJA

Wynik atrapy zależał od `timing.substeps`, bo cel 607Ah z cyklu mastera trafiał do napędu
w pierwszym podkroku (n-krotny impuls FF prędkości i pola krokowca). Rdzeń C dostaje
`lrt_machine_step_cycle(m, dt, n)`: napędy w CSP w stanie „praca” widzą cel liniowo rozłożony na
podkroki (jak interpolacja 60C2h w napędzie i stepgen). Domyślne `substeps` = 4 — przy 1 krok
całkowania 1 ms jest za gruby dla krokowca przy G0. Wynik zbieżny dla n ≥ 2 (raport
`docs/raporty/plant_substeps.md`). Konsekwencja dla M5: generator EtherCAT ustawia 60C2h równe
okresowi wątku serwo. Model, nie maszyna. NIEZWERYFIKOWANE NA SPRZĘCIE.

## Sesja 036 — poziomy dostępu · 2026-10-24 · Claude · PROPOZYCJA

Role operator < technolog < serwis w `core/linumert/access` (bez UI). PIN tylko jako `hashlib.scrypt`
(n=2^14, r=8, p=1, sól 16 B), porównanie `hmac.compare_digest`, blokada 30 s po 5 błędach, audyt w tej
samej bazie SQLite obok INI (`[LINUMERT]ACCESS_DB`). Bez domyślnych PIN-ów: brak PIN-ów = kontrola
wyłączona (zgodność wstecz, uczciwy napis w GUI); PIN ustawia CLI. Uprawnienia: `tools.edit`,
`offsets.edit` (technolog), `settings`, `classic` (serwis — pełny QtDragon zawiera jego ustawienia).
Klucz z pulpitu: API `Session.set_key()`; pin HAL do podłączenia przy pulpicie. Role nie są funkcją
bezpieczeństwa (CLAUDE.md §6).

## Sesja 007 — tłumaczenia Qt ekranu · 2026-10-24 · Claude · PROPOZYCJA

Teksty operatora przez `translate(kontekst, tekst)` z `screens/linumert/linumert_i18n.py`
(forma rozpoznawana przez pylupdate5; `tr(kontekst, tekst)` jest odczytywana błędnie). Tekst źródłowy
po angielsku (docelowy język domyślny skórek), tłumaczenie PL w `screens/linumert/i18n/linumert_pl.ts`.
Język: `LINUMERT_LANG`, potem `[LINUMERT]LANGUAGE` w INI, domyślnie `pl` (bez zmiany zachowania dla
operatora). Ekran ładuje `.qm`, jeśli istnieje, a w przeciwnym razie czyta `.ts` wprost (`TsTranslator`),
więc `lrelease` nie jest zależnością budowy. Kompletność PL pilnuje `tools/i18n_check.py` w testach.
Istniejące napisy przechodzą na `translate()` w sesji 037; mechanizm skórek (`linumert_skin_strings`)
pozostaje do ujednolicenia tamże.


## Sesja 062 — priorytet właściciela · 2026-10-24 · Codex
Właściciel polecił scalić #125 po zielonym linuxcnc i rozpocząć 062. Wykonano
merge b2ee924; generator M5 wyprzedza pozostałe otwarte kryteria wcześniejszych
kamieni, których status pozostaje bez zmian. Zależność 061 scalona w #125.
Krok 1 zapewnia backup/diff; konfiguracje sprzętowe wymagają jawnego mapowania
E-STOP i pełnego kontraktu bezpieczeństwa przed generowaniem HAL.

## Sesja 062 — reguły generatora INI/HAL · 2026-10-24 · Claude · PROPOZYCJA

Generator (`core/linumert/machine/configgen.py`) nie wprowadza nowych liczb poza tymi regułami:
jointy = napędy osi w kolejności `drives:` bez wrzeciona (jak ramka LRT-NET); `HOME` = programowa
granica po stronie bazy przesunięta 4 mm do środka; `HOME_OFFSET` = pozycja krańcówki wspólnej
z bazą; brama: `HOME_SEQUENCE` ujemne; `FERROR` 2,0 / `MIN_FERROR` 0,5; `OFFSET_AV_RATIO` 0,2 dla Z
(D38); bez `HOME_USE_INDEX` do czasu EtherCAT (063). Dla tych reguł wynik `plant` dla
`mill_servo_table` jest instrukcja po instrukcji równy ręcznej konfiguracji
`config/plant/linumert_plant_xyz` (test golden). Skala: Plant — model Plant, sprzęt —
`drive_real.counts_per_unit` (ta sama mechanika szablonu). Wyjście `hardware`: monitor E-STOP
wprost do `iocontrol.0.emc-enable-in`, reset fizyczny, grzyb HMI poza torem bezpieczeństwa,
sygnał życia PC na zadeklarowane wyjście — wynik przechodzi `deployment --hal-from-ini`;
generator odmawia bez pinu E-STOP, heartbeat lub monitora watchdoga. Piny fizyczne podaje
`machine.yaml` (`hardware.inputs/outputs/step_dir`), generator ich nie zgaduje. Generator jest
w rdzeniu i leniwie importuje `linumert_plant` (biblioteka szablonów napędów).
NIEZWERYFIKOWANE NA SPRZĘCIE.


## Plant — cel strojenia dynamiki · 2026-10-25 · decyzja właściciela

Model-Author: Codex. Właściciel doprecyzował cel Plant podczas diagnostyki M1:
model ma zachować bezwładność masy i odpowiedź napędu, również przy hamowaniu.
Sam fizyczny uchyb, przeregulowanie lub droga zatrzymania nie stanowią błędu systemowego.
Osobno oceniamy fizyczną odpowiedź, przekroczenie zadanej tolerancji odbioru oraz
potwierdzony błąd implementacji/komunikacji; przekroczenie progu nie dowodzi błędu Plant.
Celem jest dobór największych użytecznych przyspieszeń i hamowania przy ruchach G0
oraz bardzo szybkich ruchach roboczych G1, bez uchybu poza dopuszczalną tolerancją
lub z jego jawną kontrolą. Obniżenie przyspieszenia to punkt porównawczy, nie cel
optymalizacji. Badamy rampy, nastawy napędu i mechanizmy LinuxCNC, zachowując LinuxCNC
jako jedyny planer; nie wygładzamy sztucznie wyjścia modelu i nie osłabiamy kryteriów
wyłącznie dla PASS. Należy rozdzielić dynamikę modelu od opóźnienia toru sprzężenia.
Powiązanie: M1/026, LEGACY-RUNTIME oraz istniejące modele 011/012 i ich scenariusze;
nie otwiera to nowej równoległej roadmapy ani nie zmienia kolejności odbiorów.
Dowód porównawczy i ograniczenia: `raporty/prototypy/M1_FIRST_MOTION_2026-10-25.md`.
NIEZWERYFIKOWANE NA SPRZĘCIE.


## Plant — dobór przyspieszeń z budżetu uchybu · 2026-10-25 · Claude · PROPOZYCJA

Wykonanie decyzji właściciela „Plant — cel strojenia dynamiki”: `tools/tune_accel.py` (moduł
`linumert_plant.accel_tuning`) dla każdej osi szuka największego `max_acceleration`, przy którym test
ruchu (bazowanie, szybki przejazd tam i z powrotem) kończy się bez alarmu napędu, bez zgubionych kroków
i z uchybem osi w **jawnym budżecie** (domyślnie 0,2 mm, jak w `first_motion`). Uchyb z bezwładności
nie jest błędem; budżet jest tolerancją odbioru, nie zerem. Zalecane przyspieszenie to 0,9 największego
przechodzącego, sprawdzone osobnym przebiegiem. Wynik dotyczy modelu Plant, nie fizycznej maszyny.
Bez wygładzania wyjścia modelu i bez zmiany progów scenariuszy; zmienia się tylko dana wejściowa
`machine.yaml` (z `--write`). Ograniczenie zrywu i filtr tłumiący drgania (input shaping) to osobne,
późniejsze kroki. NIEZWERYFIKOWANE NA SPRZĘCIE.

## README i ISO do testów na laptopie · 2026-10-25 · decyzja właściciela
Model-Author: Codex. Właściciel zlecił nowy README strony repozytorium, aktualizację
kamieni milowych i nowe ISO do własnego testu na laptopie. To jawny priorytet
publikacji w ramach 077/078 i ISO-ACCEPTANCE; wcześniejsze odbiory M1–M6 pozostają
otwarte. README korzysta z plan.json, bez drugiej ręcznej listy statusów.
Obraz live amd64 powstaje z opublikowanego main przez istniejący workflow ISO;
SHA źródeł i SHA-256 obrazu są częścią przekazania. Budowa/publikacja nie oznaczają
odbioru startu, instalacji ani kwalifikacji RT laptopa. Claude kontynuuje 033.

## Priorytet M2 — decyzja właściciela 2026-10-25
Model-Author: Codex. Po aktualizacji README właściciel wskazał wiersz M2 (3/12)
i polecił skupić rozwój na ekranie linumeRT na bazie QtDragon. To jawna zmiana
kolejności: bieżące prace prowadzą do odbioru sesji 028–038. Otwarte M1/G1 nie są
uznawane za PASS ani usuwane z rejestru; istniejący PR diagnostyki #153 pozostaje
do rozliczenia, bez uruchamiania kolejnej pełnej serii. Claude/033 i ISO pozostają
odrębnymi zakresami. Pierwszy krok 028: wymagana specyfikacja funkcjonalna i audyt
już istniejącej powłoki, potem brakujące funkcje i rzeczywisty odbiór GUI.

## Kierunek HMI i pomoc Claude — decyzja właściciela 2026-10-25
Model-Author: Codex. Skórki i obrazy są luźną inspiracją wizualną, a nie kontraktem
wiernego odwzorowania czterech kompozycji. Docelowe HMI rozwijamy według pracy
operatora, wykorzystując ich charakter i istniejące moduły prezentacji. Codex
implementuje integrację z QtVCP; Claude pomaga odbiorem na laptopie EndeavourOS.
Nie zastępuje to istniejących wymagań funkcjonalnych, kanału ACTION/STATUS ani HAL.
Historyczne kryterium „cztery faktycznie odrębne aplikacje” z roadmapy skórek
nie jest warunkiem bieżącego zlecenia. Nie zaliczamy nieodebranego zakresu.

## Kontynuacja po odbiorze Claude — polecenie właściciela 2026-10-25
Model-Author: Codex. Po pomyślnych testach Claude na laptopie EndeavourOS kontynuujemy
rozwój HMI w M2; ukończone zmiany na końcu scalamy przez PR po wymaganych kontrolach.
Nie trzeba ponownie pytać o zgodę na kontynuację lub scalenie. Wynik dotyczy konkretnego
SHA i zakresu; zielone CI nie zastępuje odbioru Claude. Błędy poprawiamy i ponawiamy
odbiór przed scaleniem. Skórki pozostają luźną inspiracją wizualną.

## Skórki HMI: odrębny wygląd i główny ekran holograficzny — decyzja właściciela 2026-10-25
Model-Author: Claude. Po odbiorze #163 (2ae9103) właściciel potwierdził działanie selektora
widoku i zażądał: (1) wyraźnie odmiennego wyglądu zakładek każdej z czterech rodzin skórek,
(2) jednego głównego ekranu w stylu sci-fi/cyberdeck, w którym kształty i menu są nakładką,
a pod spodem leżą prostokątne podglądy symulacji obróbki detalu (z narzędziem) i symulacji
z widokiem na maszynę. Wpisane jako rozszerzenie HMI-OWNER-SKINS sesji 028; nie zmienia
kolejności M2 ani nie otwiera osobnej roadmapy. Kierunek wizualny nie oznacza kopiowania
cudzych znaków i grafik (WYTYCZNE_IP.md). Prowadzi Codex (D32); Claude odbiera zrzutami.

## Dopracowanie otwartych gałęzi — właściciel 2026-10-25
Model-Author: Codex. Właściciel polecił kolejno dopracować wszystkie otwarte gałęzie,
zaczynając od jednej i dopiero potem przechodząc do następnej. Bieżący zakres:
#163 HMI, zależny #161, #160 raport ISO oraz #159 biblioteka maszyn.
Każdy zakres otrzymuje przegląd i poprawki konkretnych problemów; testy laptopa
nadal wykonuje Claude. Oczekiwanie na odbiór nie oznacza zakończenia ani zgody
na scalenie nieodebranego SHA. Historyczne lokalne gałęzie nie są kasowane.

## Polecenie właściciela — scalenie rozpoczętych PR i gałęzi (2026-10-26)

Model-Author: Codex. Właściciel: „scalaj wszystkie pr i branches”. Obejmuje #172–174
(LIMITS-PREFLIGHT, rodzice 031/051) oraz #175/#177 (rozpoczęta diagnostyka 069).
Przed scaleniem naprawiamy odtworzone błędy, testujemy i rozliczamy CI; zachowujemy
historię przez merge commit i lokalne dane operatora. Polecenie obejmuje domknięcie
rozpoczętych porcji, nie zamyka wcześniejszych bramek ani całej sesji 069. Po scaleniu
wracamy do najwcześniejszego otwartego kryterium rejestru.

## Licencja PyQt5 a dystrybucja na GPL-2.0 — 2026-10-26 · Claude · PROPOZYCJA

Model-Author: Claude. Powód: kontrola licencji (Grok, 2026-10-26) wskazała PyQt5 (GPL-3.0-only) jako
konflikt z D14 („całość rozpowszechniana na GPL-2.0”). `docs/LICENCJE.md` miał ten punkt jako „do
potwierdzenia” (sesje 005/080). Poniżej stan faktyczny i rekomendacja; **to nie jest porada prawna** —
ostateczne rozstrzygnięcie przed publiczną premierą (sesja 080).

**Stan faktyczny (repozytorium `main`, 2026-10-26)**
- ~50 plików ekranu `screens/linumert/` importuje `PyQt5` bezpośrednio (nie przez `qtpy`; `qtpy` jest tylko
  w 2 plikach), plus `core/linumert/diag/doctor.py` i ~45 plików testów. Nasze pliki mają nagłówek
  `SPDX-License-Identifier: GPL-2.0-or-later`.
- Kopia bazowa QtDragon (`linumert_upstream_handler.py`) importuje `PyQt5` i `qtvcp.*`; QtVCP w LinuxCNC 2.9
  jest zbudowany na PyQt5 — każda instalacja ekranu QtVCP ma tę zależność niezależnie od nas.
- `UPSTREAM.md` zapisuje licencję kopii jako „GPL-2.0 (LinuxCNC, COPYING)”; nie sprawdzono, czy poszczególne
  pliki QtVCP mają klauzulę „or later”.

**Ocena (do potwierdzenia)**
1. Nasz kod jest GPL-2.0-or-later, więc połączone dzieło może zostać rozpowszechnione na GPL-3.0, jeśli
   wszystkie składniki ze strony LinuxCNC/QtDragon też dopuszczają „or later”. Wtedy PyQt5 (GPL-3.0) nie
   blokuje dystrybucji — blokuje ją tylko wyłączna GPL-2.0-only w którymś linkowanym składniku.
   Stwierdzenie „realny konflikt” (Grok) jest więc możliwe, ale **niezweryfikowane**.
2. Sformułowanie D14 „na GPL-2.0” jest zbyt wąskie; zamiast tego: „GPL-2.0-or-later, dystrybucja całości
   zgodnie z najsilniejszą z licencji składników (GPL-3.0 przy PyQt5)”.
3. Migracja na PySide6 (LGPL) oznacza odejście od QtVCP z LinuxCNC 2.9 (PyQt5) lub utrzymanie własnej
   gałęzi: koszt wysoki (~50 plików ekranu + testy), korzyść licencyjna niepewna.

**Rekomendacja**
- Nie migrować do PySide teraz. Zostać przy PyQt5/QtVCP (zgodnie z D02).
- Zadania weryfikacyjne przed sesją 080: (a) sprawdzić nagłówki licencyjne plików QtVCP/QtDragon użytych w
  kopii (czy „GPL-2.0-or-later”); (b) ustalić z opinią prawną, czy dystrybucja na GPL-3.0 jest
  dopuszczalna dla projektu z kodem IgH/lcec (GPL-2.0, osobne procesy/moduły); (c) zaktualizować D14 i
  `docs/LICENCJE.md` po wyniku; (d) opcjonalnie: koszt przejścia na `qtpy` we wszystkich plikach ekranu.
- Do czasu wyniku: dystrybucja binarna/obrazu z PyQt5 wstrzymana, repozytorium źródłowe bez zmian.

## Ekran operatora w HTML/WebGL obok QtDragon — 2026-10-26 · Claude · PROPOZYCJA, kierunek POTWIERDZONY przez właściciela

Model-Author: Claude. Powód: właściciel (2026-10-26) uznał, że Qt/QSS nie pozwala zrobić zaplanowanych skórek
(cyberdeck i własny styl sci-fi), i zgodził się na HTML + WebGL. **To zmienia D02/D03 i kolejność z decyzji
„Priorytet M2” (2026-10-25: rozwój ekranu na bazie QtDragon) — wchodzi w życie dopiero po potwierdzeniu
właściciela w tym pliku.** Do tego czasu M2 i QtDragon bez zmian.

**Propozycja**
1. Warstwa wyświetlania (skórki, widok 3D symulacji, DRO, podgląd ścieżki) w przeglądarce: HTML/CSS + WebGL
   (three.js lub czysty WebGL; wybór w PoC). Nowe zależności JS → wpis w `LICENCJE.md`/`PROVENANCE.md` (MIT).
2. Brama LinuxCNC ↔ przeglądarka: mały proces Pythona poza RT (FastAPI + WebSocket, jak panel Plant), który
   czyta `linuxcnc.stat()` i wysyła polecenia przez `linuxcnc.command()`. Żadnej logiki bezpieczeństwa w
   przeglądarce: E-STOP to obwód sprzętowy, ekran tylko pokazuje stan (CLAUDE.md §6). Polecenia tylko po
   lokalnym gnieździe/loopback, z tokenem sesji.
3. Rdzeń `linumert` (generatory, narzędzia, alarmy, `.lnx`) i symulacja bez zmian — przeglądarka jest tylko
   drugim klientem tych samych kontraktów (D05, HAL `linumert.*`).
4. QtDragon pozostaje jako działający ekran awaryjny do czasu równoważności funkcji web (bramka odbioru, nie
   data). Skórki Qt (`linumert_skin_*`) zamrożone, bez nowych funkcji.
5. Skórki: cyberdeck oraz własny styl sci-fi z własną paletą, kształtami i nazwami. **Bez nazwy, logo i układu
   „Star Trek”/LCARS (własność Paramount; WYTYCZNE_IP.md)** — nazwa skórki własna.
6. Skutek uboczny: znika zależność ekranu od PyQt5 (GPL-3.0) z propozycji „Licencja PyQt5…” (wersja web nie
   linkuje Qt); nie rozstrzyga to dystrybucji kopii QtDragon, dopóki jest wydawana.

**Ryzyka**
- Duży zakres: ~50 plików ekranu Qt do odtworzenia; ekran wymaga przeglądarki na maszynie (kiosk Chromium) i
  weryfikacji opóźnień (wejścia MPG/jog nie mogą zależeć od przeglądarki — sprzęt/HAL, nie UI).
- Kolizja z priorytetem M2 (sesje 028–038): trzeba ustalić, czy M2 zamykamy na QtDragon, czy web przejmuje
  odbiór GUI.

**Pierwszy krok (po potwierdzeniu):** PoC `web-hmi-poc` — brama + jedna strona z DRO i prostą sceną WebGL w
stylu cyberdeck, na atrapie `linuxcnc` i na LinuxCNC sim; kryterium: 30 FPS, stan osi i jog z przeglądarki, test
bez LinuxCNC. NIEZWERYFIKOWANE NA SPRZĘCIE.

**Decyzja właściciela (2026-10-26, „ok zatem zaniechać prace na GUI, by nie marnować mocy”):**
- Kierunek HTML/WebGL potwierdzony; **zaniechać dalszych prac nad GUI Qt** (QtDragon/QtVCP, skórki `linumert_skin_*`, strony ekranu w `screens/linumert/`, testy GUI Qt). To zastępuje decyzję „Priorytet M2” z 2026-10-25 w części dotyczącej rozwoju ekranu Qt.
- Dotyczy wszystkich modeli (Claude, Codex, ChatGPT). Otwarte PR-y GUI Qt (np. #180) nie są rozwijane dalej; scalić lub zamknąć decyduje właściciel. Naprawy błędów blokujących działanie ekranu awaryjnego i bezpieczeństwa wciąż dozwolone.
- Rdzeń `linumert`, Plant, HAL, generatory, symulacja i alarmy działają dalej bez zmian.
- Następny krok: PoC `web-hmi-poc` (brama + strona z DRO i sceną WebGL, atrapa `linuxcnc`).

## Synteza i domknięcie otwartych gałęzi — polecenie właściciela 2026-10-26

Model-Author: Codex. Właściciel polecił dokonać syntezy z Claude i domknąć otwarte gałęzie.
Łączymy potwierdzony kierunek HTML/WebGL z gotowym backendem CAM i istniejącą integracją
Qt w #184. Zachowujemy wykonaną pracę i kompatybilność `.lnx`; po domknięciu tej porcji
nowe GUI rozwijamy w kliencie web, a Qt utrzymujemy jako ekran awaryjny.
Poprawka routera tekstu/JOG jest naprawą działania istniejącego ekranu, nie nowym kierunkiem Qt.
Kontrakt i zasady współpracy zsynchronizowano; szczegóły w `SYNTEZA_MODELI_2026-10-26.md`.
`WEB-HMI-POC` jest następnym zakresem rejestru. Bramka licencyjna, odbiory pulpitu,
RT/sprzętu i całych kamieni pozostają otwarte; decyzja nie uruchamia publikacji binarnej.

## Praca nocna nad funkcjami — polecenie właściciela 2026-10-26

Model-Author: Codex. Właściciel polecił pracować nad kodem do rana, z pierwszeństwem nowych
funkcji; optymalizacja dopiero po rzeczywistym wykonaniu wszystkich pozycji roadmapy.
Koniec nocnej kontynuacji przyjęto na 2026-10-27 07:00 Europe/Warsaw.
Najpierw domknięcie rozpoczętych PR-ów, potem funkcje z rejestru zgodnie z syntezą i kierunkiem
web HMI. Ręcznych odbiorów i prób sprzętowych nie oznaczamy jako wykonanych bez dowodów.
Praca trwa małymi porcjami z testami i pushem; CI oczekujące/czerwone nie jest zgodą na merge.

## Backend CNC i cykle — polecenie właściciela 2026-10-27

Model-Author: Codex. Właściciel przydzielił Codexowi backend obsługi napędów oraz cykli
frezowania, toczenia, szlifowania, generowania ścieżek G-code i płaskorzeźb ze STL.
To jawne rozszerzenie zakresu poza dotychczasowy podział HMI; Claude kontynuuje web/GUI.
Priorytet pierwszej porcji: użyteczny backend STL → raster 3D → G-code, powiązany
z 041/043/051. Reużywamy backendowy czytnik z #184, bez rozwijania zamrożonych stron Qt.
Pozostałe rodziny cykli i napędy są kolejnymi porcjami wspólnego backendu, nie osobnymi
implementacjami dla skórek. Odbiory M1/M2 i dalsze bramki pozostają otwarte; brak zmian RT/HAL.
Pierwszy raster obejmuje frez kulisty, górną obwiednię i wykańczanie przygotówki po zgrubnej;
nie jest jeszcze strategią zgrubną, obsługą podcięć ani kwalifikacją sprzętu.

## Sprint zespołowy M2 — polecenie właściciela 2026-10-27

Model-Author: Codex. Właściciel polecił odtworzyć role zespołu z issue #181, rozdzielić
niewykonane zadania roadmapy i wdrożyć wynik w godzinę (14:43–15:43 UTC). Dostępne
są cztery instancje Codex: koordynacja/integracja, backend, klient web, przegląd/odbiór.
Nie deklarujemy udziału Claude/Gemini/Groka. Wybrano istniejący WEBHMI-POC i sesje
028/029: przyrostowy JOG w przeglądarce oraz rzeczywisty odbiór przeglądarki/LinuxCNC.
Zależności otwarte: pełne MPG/pulpit, niezależny watchdog HAL i sprzęt; sprint nie zamyka
całych sesji ani bramek. Pozostały plan zachowuje kolejność; lokalnej pracy ATC nie przejmujemy.
Raporty co około 10 minut w #181, kod w osobnym checkoutcie, scalenie po zielonych kontrolach.

## Darmowe czaty jako jedyny zespół — bezwzględne polecenie właściciela 2026-10-27

Model-Author: Codex. Organizując ekipę i raporty według #181, używać wyłącznie
darmowych czatów już zalogowanych w przeglądarce właściciela. Nie uruchamiać kolejnych
sesji Claude, płatnych API ani zastępować tej ekipy subagentami Codex. Dotychczasowe
cztery instancje Codex w sprincie były inną organizacją niż wskazana przez właściciela;
dalsze delegowanie w ten sposób zakończono. Kod już wykonany podlega zwykłym testom
i integracji, bez przypisywania go innym modelom. Dokładna, nadrzędna reguła:
WSPOLPRACA_MODELI.md, „Bezwzględna reguła zespołów i raportów”.

## Precyzja wartości i odbiór pozycjonowania — polecenie właściciela 2026-10-27

Model-Author: Codex. Właściciel określił rozdzielczość pozycji 0,0001 mm, obliczeń
0,000001 mm oraz akceptację bezwzględnego błędu pozycjonowania poniżej 0,001 mm.
Wartość 0,999999994 mm dla zadania 1 mm jest poprawna; nie wymagamy zgodności
bitowej ani dokładniejszych wyników. Kontrakt zapisano w CLAUDE.md. Test kroku
WebHMI wymaga błędu <0,001 mm zamiast wcześniejszego progu 0,002 mm. Test stabilności
po STOP pozostaje osobny; nie zmieniono limitów, fizyki, safety ani typów liczbowych.

## Odłożenie HMI i priorytet backendu — polecenie właściciela 2026-10-27

Model-Author: Codex. Właściciel polecił na razie odłożyć HMI i zająć się ważniejszymi
zakresami. Dalszy wybór technologii ekranu pozostaje otwarty; nie rozpoczynamy migracji
GUI ani nowych prac wizualnych. To jawna zmiana bieżącego priorytetu względem 028/029.
Wybrana porcja backendu: 066, niespójność pozycji magazynu pomiędzy Plant a generowanym
makrem M6 oraz kontrola geometrii przed eksportem. Korzystamy z istniejącego modelu
magazynu i jednego machine.yaml. Pełny ATC i wcześniejsze bramki pozostają otwarte.

## Kontynuacja beta bez GUI — 2026-10-29

Model-Author: Codex. Właściciel wskazał jawnie checkout linumeRT-beta i kontynuację
według AGENTS.md. Zakres bieżącej porcji: zgodność ochrony transportów REST/WS
w beta/, powiązana z 028/029. Nie wznawiamy prac wizualnych ani edycji lite.
Odbiory LinuxCNC/Plant i wcześniejsze bramki pozostają otwarte.

## PROPOZYCJA: bezpieczna wysokość Z generatorów CAM — 2026-11-01

Model-Author: Claude. Generatory piszą `G53 G0 Z0`, a wszystkie przykładowe machine.yaml mają
`soft_limits` Z do -1, więc LinuxCNC odrzuca każdy taki program. Generator nie zna maszyny.
W beta/ usługa zamienia dokładnie tę linię na `[AXIS_Z]MAX_LIMIT` aktywnej konfiguracji
(`MachineService.localize_gcode`) przy `cam.generate` i kompilacji `.lnx`. Odrzucone: pole w każdym
generatorze (nie obejmuje zapisanych `.lnx`), `#<_ini[...]>` (analiza offline nie zna INI),
`soft_limits` Z do 0 (krańcówka jest na -0,5). Na `main` problem nadal istnieje. Właściciel może
wybrać inne rozwiązanie. NIEZWERYFIKOWANE NA SPRZĘCIE.

## PROPOZYCJA: cisza łącza LRT-NET liczona w czasie rzeczywistym — 2026-11-03

Model-Author: Claude. `lrt_net.connected` opadało po `timeout-cycles` (20) **cyklach** bez odpowiedzi.
W uspace bez RT (WSL, CI) wątek servo bywa wstrzymany na 19–79 ms, a `rtapi_app` nadrabia zaległe
okresy seriami bez przerw (`Posix::wait` nie śpi, gdy termin minął). Plant nie zdąży odpowiedzieć
na ramki wysłane co kilka µs, więc seria wyglądała jak 20 ms ciszy → fałszywy E-STOP w trakcie G38.2
(rzadkie czerwone próby testów sondy). Teraz cisza to czas rzeczywisty (`rtapi_get_time`) od ostatniej
odpowiedzi; próg bez zmian: `timeout-cycles × okres` (20 ms przy 1 ms). Przy równych cyklach działanie
identyczne; prawdziwa cisza Plant ≥ 20 ms nadal otwiera łańcuch E-STOP (test `test_plant_stall_drops_link`).
Odrzucone: większe `timeout-cycles` (luzuje próg bezpieczeństwa), ponawianie testów (ukrywa przyczynę),
priorytet RT w WSL (brak uprawnień). Właściciel może wybrać inaczej. NIEZWERYFIKOWANE NA SPRZĘCIE.

## Jeden ekran: WebHMI — polecenie właściciela 2026-11-03

Model-Author: Claude. Po przeglądzie stanu (84 sesje: 39 ukończonych, 30 częściowych, 15
planowanych; bramka G2 nieprzekroczona) właściciel wybrał **WebHMI** (`webhmi/`) jako jedyny
rozwijany ekran operatora. Zamyka to otwarty wybór technologii z „Odłożenie HMI i priorytet
backendu” (2026-10-27). QtDragon (`screens/linumert/`) pozostaje ekranem awaryjnym: tylko
poprawki błędów blokujących, bez nowych funkcji i skórek. D36 dotyczy WebHMI.

**PROPOZYCJA (do potwierdzenia przez właściciela) — kolejność:**
1. Domknąć otwarte PR (#204, #207, #206, #205); drafty #194 i #203 zamknąć albo scalić.
2. Bramka G2 jako jeden pionowy przekrój w WebHMI na Plant (LinuxCNC 2.9): włączenie,
   bazowanie, JOG, zero detalu / sonda, wczytanie programu, AUTO, alarm i Reset. Każdy krok
   kliknięty w przeglądarce, ze zrzutem, i z testem `linuxcnc` w CI.
3. Dopiero potem nowe funkcje. Backend `beta/` służy jako zaplecze WebHMI, nie jako osobny
   produkt; edycja `lite` nie jest rozwijana.

**PROPOZYCJA — odłożone do przekroczenia G2:** 063 (EtherCAT), 067 (kreator), 068 (latencja),
071 (strojenie), 073–076 (wtyczki i społeczność), 5 osi z 065, karuzela/parasol z 066, materiał
2.5D, widok 3D i STL (055, 057, 059), CAM relief/tekst. Statusy w `plan.json` bez zmian.

## PROPOZYCJA: wycofanie Z generatorów CAM na main — 2026-11-01

Model-Author: Claude. Generatory piszą `G53 G0 Z0`, a przykładowe machine.yaml mają `soft_limits` Z
do -1, więc LinuxCNC odrzuca taki ruch („would exceed Z's positive limit”). Generator nie zna maszyny,
dlatego zamianę robi warstwa wyżej: `compile_program(..., safe_z=)` podmienia dokładnie tę linię,
a ekran cykli podaje `limits.safe_z_from_ini` (`[AXIS_Z]MAX_LIMIT`, w jednostkach programu, zaokrąglone
w dół). Bez `safe_z` tekst się nie zmienia (testy golden). Maszyna z limitem 0 dostaje ten sam program.
Odrzucone: pole w każdym generatorze (nie obejmuje zapisanych `.lnx`), `#<_ini[...]>` (analiza offline
nie zna INI), `soft_limits` Z do 0 (krańcówka jest na -0,5), `positions.safe_z` (nie ma go w INI, które
ekran czyta; do rozważenia, jeśli wycofanie ma mieć zapas poniżej limitu).
Ekran: `btn_goto_sensor_clicked` QtDragon też jechał `G53 G0 Z0` i po odrzuceniu ruszał w XY na bieżącej
wysokości; nadpisanie w `linumert_handler.py` używa MAX_LIMIT i przerywa dojazd. To poprawka błędu
sterowania, dozwolona mimo zamrożenia Qt. Właściciel może wybrać inne rozwiązanie.
NIEZWERYFIKOWANE NA SPRZĘCIE.

## PROPOZYCJA: E-STOP z LinuxCNC w łańcuchu konfiguracji Plant — 2026-11-03

Model-Author: Claude. W konfiguracji Plant uruchamianej bez ekranu Qt (`HMI_ESTOP_BYPASS`, testy, WebHMI)
`STATE_ESTOP` z API wracał od razu do `ESTOP_RESET`: obejście grzyba HMI trzymało łańcuch zamknięty,
a zatrzask nie miał wejścia od LinuxCNC. Generator Plant (`render_plant_hal`) i
`config/plant/linumert_plant_xyz` dodają `estop_chain_sw`: `linumert.io.user-enable`
(`iocontrol.0.user-enable-out`) szeregowo przed `estop_latch.ok-in`. Ten człon tylko odbiera
zezwolenie (D35); reset nadal wyłącznie przez `iocontrol.0.user-request-enable` → `estop_latch.reset`.
To przeniesienie poprawki z bety (2026-11-01). Konfiguracja sprzętowa bez zmian. NIEZWERYFIKOWANE NA SPRZĘCIE.

## Rozwój pionowy pełnego linumeRT i cel main — polecenie właściciela 2026-11-05

Model-Author: Codex. Właściciel zlecił rozwinąć prepare → verify → run → report
i zapisać to jako cel, następnie doprecyzował: „to nie ma byc lite to ma byc scalone
do main glownego projektu linumert”. Zakres dotyczy pełnego linumeRT i WebHMI,
z PR/merge do main dla ukończonych porcji. Zastępuje to wybór osobnej edycji lite.
Kontrakt: docs/WORKFLOW_ZADANIA.md; statusy i powiązania z pierwotnymi sesjami
w czterech rozszerzeniach VERTICAL-* wspólnego rejestru. To jawna zmiana bieżącego zakresu;
wcześniejsze bramki, odbiór operatora oraz hardware nie są automatycznie zaliczone.
Zmiany z lite integrujemy selektywnie, zachowując funkcje pełnej edycji
i uwzględniając istniejące prace natywne, napędy oraz otwarte PR.

## PROPOZYCJA: WebHMI w łańcuchu E-STOP przez watchdog HAL — 2026-11-04

Model-Author: Claude. Brama WebHMI z `--hal` tworzy te same piny `linumert.hmi-*` co ekran Qt
i dołącza do łańcucha D35 (`config/hal/linumert_webhmi_postgui.hal`). Sygnał życia: karta
przeglądarki wysyła `{"alive":1}` co 250 ms, brama przełącza `hmi-heartbeat` tylko przy żywej
karcie i działającym obiegu. Podwójny Reset (D37) w WebHMI = impuls `hmi-ack`, ponowne uzbrojenie
watchdoga i `ESTOP_RESET`; zatrzask HAL nadal odrzuca reset przy otwartym obwodzie safety. To
zawęża dotychczasową zasadę „brama nie zwalnia E-STOP”: bez `--hal` brama dalej odmawia.
Ukryta karta jest dławiona przez przeglądarkę i może dać E-STOP — przyjęte jako fail-safe;
właściciel może wybrać inaczej (np. dłuższy limit albo ostrzeżenie zamiast E-STOP).
Odbiór: `docs/raporty/G2/WEBHMI_WATCHDOG_2026-11-04.md`. NIEZWERYFIKOWANE NA SPRZĘCIE.

## PROPOZYCJA: każda operacja programu dialogowego z własnym numerem O — 2026-11-05

Model-Author: Claude. Polecenie właściciela (czat, 2026-11-05): „dajcie poprostu numery, każda
kolejna operacja inny numer o, a w komentarzu komentarz i więcej info”.

- Kompilator `.lnx` owija każdy włączony krok blokiem `oN if [1]` … `oN endif`, gdzie
  N = numer kroku × 100 (krok 2 → `o200`). Numer jest stały względem `.lnx` (krok wyłączony
  nie przesuwa numerów kolejnych). Numery N+1…N+99 są do dyspozycji generatora tej operacji.
- Kompilator odrzuca (P-5013) numer O z linii generatora równy numerowi operacji albo użyty
  już w innym kroku: dwie operacje nigdy nie dzielą numeru bloku O.
- Pod istniejącą etykietą `( krok N: … )` dochodzi komentarz
  `( OP N [oN00]: <rodzaj> | T D S M3/M4 | F FZ | Z min..max <jednostki> )`. Narzędzie pochodzi
  z ostatniego kroku `tool_change`, średnica z pola `tool_d` albo z bazy narzędzi, a zakres Z
  ze słów Z generatora (bez G53). To informacja dla operatora i narzędzi, nie analiza ścieżki.
- Dlaczego `if [1]`: LinuxCNC nie ma etykiety O bez słowa sterującego. `if [1]` wykonuje się
  dokładnie raz, nie zmienia stanu modalnego, a task LinuxCNC wykonuje taki program w AUTO
  i od linii wewnątrz bloku (`tests/test_op_blocks_linuxcnc.py`, LinuxCNC 2.9 + Plant).
  Parser zapasowy (bez LinuxCNC) wykonuje treść i notuje pominięte linie O.
- Skutek: `.ngc` istniejących programów `.lnx` po ponownej kompilacji ma dodatkowe linie
  (komentarz OP, `oN if [1]` / `oN endif`). Linie ruchu są identyczne (złote kopie
  porównane bez dodanych linii). `beta/` bez zmian.
- Dalej (osobno): numer operacji w WebHMI (bieżąca operacja, start od operacji zamiast od
  linii), wyłączenie notatki o nieznanym narzędziu dla `o<lrt_*> call` po scaleniu #212.

NIEZWERYFIKOWANE NA SPRZĘCIE.

## DECYZJA właściciela: jeden projekt, wszystko w main — 2026-11-05

Model-Author: Claude. Polecenie właściciela: „to ma być jeden projekt, chcę wszystko poscalać do main”.
Edycja lite (`codex/lite-backend`, PR #203) przestaje być osobną gałęzią rozwoju; jej backend trafia
do main **dodatkowo**, bez usuwania GUI, WebHMI, panelu Plant, konfiguracji sprzętowej ani ATC.
- Szablony i moduły napędów (`drive_library`, `drive_real`, `drive_template`, `machine_drives`)
  przeniesione z Plant do `core/linumert/machine/drives/` (szablony w `templates/`), aby rdzeń
  nie importował Plant (CLAUDE.md §3 i §5a zaktualizowane w tym samym commicie).
  `linumert_plant.drive_*` zostają jako aliasy zgodności wstecznej.
- Polecenie `linumert-lite` (CLI backendu), `linumert-headless` (DISPLAY bez okna) i
  `linumert-plant` są wspólnymi punktami wejścia main. Eksport `linumert-lite config` daje sim/Plant
  z DISPLAY headless; pełna edycja dalej generuje `qtvcp linumert` i cel `hardware`.
- Dalsze etapy z `docs/roadmap/LITE_VERTICAL.md` (prepare → verify → run → report) powstają na main.
- Kopia `beta/` (PR #202, scalona 2026-11-02) jest nadal osobnym drzewem kodu; jej ujednolicenie
  z `core/` to osobny krok. NIEZWERYFIKOWANE NA SPRZĘCIE.

## PROPOZYCJA: natywne przyspieszenia poza RT (C11 + ctypes) — 2026-11-05

Model-Author: Claude. Pomiar `docs/raporty/WYDAJNOSC_2026-11-05.md` wskazał dwie pętle za wolne
w Pythonie: materiał symulacji (`StockMap.cut`, 0,2–4 s na program) i płaskorzeźbę z STL
(`plan_relief`, 24 s). Rozwiązanie i dylematy:
- **Język i wiązanie:** C11 bez zależności w `core/native/` (jak `plant/core`), ctypes w
  `linumert.native`. Odrzucone: C++/pybind11, cffi, Cython, numba (nowe zależności i kompilacja
  przy instalacji pakietu).
- **Kiedy biblioteka działa:** gdy istnieje `core/native/build/liblinumert_native.so`
  (`make native`, `make test-c`, hook obrazu ISO) albo `LINUMERT_NATIVE_LIB`. Import nie buduje
  biblioteki, wheel jej nie zawiera; bez niej ścieżka Pythona (wolniej, ten sam wynik).
  `LINUMERT_NATIVE=0` wyłącza. Do decyzji właściciela: budowa w maszynie wirtualnej VM-A
  (`tools/vm/post-install-ctl.sh` nie instaluje dziś `gcc`).
- **Zgodność wyników:** C wykonuje te same działania w tej samej kolejności co numpy
  (`-ffp-contract=off`), więc mapa materiału i wysokości frezu są identyczne bitowo. Jedyna
  tolerancja: suma objętości (numpy float32, C double), błąd względny ≤ 1e-6. Koszt: zmiana wzoru
  w dwóch miejscach; `tests/test_native.py` wykrywa rozbieżność.
- **Wektoryzacja przed C:** płaskorzeźba ma też wersję numpy porcjami (`ball_tip_heights`, zapas
  bez biblioteki, ok. 20×). Materiału numpy nie przyspiesza: każda próbka obniża mapę przed
  następną, a okna mają kilkaset komórek.
- **Testy:** `make test` liczy ścieżką Pythona (conftest ustawia `LINUMERT_NATIVE=0`), test
  porównawczy buduje bibliotekę do katalogu tymczasowego; `make test-c` uruchamia testy C oraz
  testy symulacji i CAM z `LINUMERT_NATIVE=1`.
- **Bez zmian (świadomie):** `parse_subset`/`MoveListBuilder` w `path.py` i `make_move`
  w `toolpath.py` (ok. 0,6 s na 32 tys. linii) czekają na scalenie PR #212, który zmienia te pliki;
  `gcode.parse` to LinuxCNC; brama WebHMI (43 µs/obieg) i ramka Plant (113 µs) mieszczą się w
  budżecie. Właściciel może wybrać inaczej. NIEZWERYFIKOWANE NA SPRZĘCIE.

## DECYZJA właściciela: C11 dla funkcji obliczeniowych i wydajnościowych — 2026-11-29

Model-Author: Codex. Właściciel preferuje możliwie szerokie użycie C, żeby linumeRT był szybki,
lekki i czytelny. Zasada dla pełnego projektu w `main` jest w `CLAUDE.md` §5b.

Istniejącą bibliotekę `core/native/` rozszerzamy wspólnymi funkcjami C11 o wąskim API.
Biblioteka ma już obliczanie ubytku materiału i wysokości frezu kulistego dla reliefu STL.
Przy wyborze dalszych przenosin pierwszeństwo mają ścieżki o dużej częstości wywołań,
koszcie obliczeń lub pamięci. Pomiar i test zgodności służą ocenie konkretnej zmiany.
Kod ma używać czytelnych nazw, jawnych jednostek i prostych struktur danych.
Podział odpowiedzialności LinuxCNC, HAL i aplikacji wynika z `CLAUDE.md`.

PRZYJĘTA.

## Najpierw podstawy i fundamenty — decyzja właściciela 2026-11-30

Model-Author: Codex · PRZYJĘTA.

Do udokumentowanego odbioru G0–G2 w pełnym linumeRT realizujemy prace wymagane
przez kryteria tych bramek oraz usuwamy ich blokery. Funkcje zbędne do odbioru
odkładamy, aby ograniczyć powtórne integracje i skrócić drogę do działającej
wersji operatorskiej. Zasada wyboru zadań obowiązuje zgodnie z
[regułami współpracy](WSPOLPRACA_MODELI.md#najpierw-podstawy-i-fundamenty).

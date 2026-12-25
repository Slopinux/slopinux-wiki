# SPAM

SPAM (Slop PAckage Manager) instaluje podpisane archiwa `.slpkg`, rozwiązuje zależności i przechowuje kolejne stany profilu. Program `spam` jest w [[live|Live]] i na [[instalacja|dysku UEFI]]. Obraz `make run` nie zawiera tego polecenia.

[[#zakres-i-profil]] · [[#instalacja-lokalna]] · [[#wersje]] · [[#aktualizacja]] · [[#usuwanie]] · [[#wycofanie-zmian]]

## Zakres i profil

Najpierw sprawdź `id`. Dwa wywołania `spam list` z różnych kont mogą prawidłowo pokazać różne wyniki.

| Zakres | Kiedy jest domyślny | Katalog stanu |
|---|---|---|
| `--user` | Zwykły użytkownik | `$HOME/.local/share/spam` |
| `--system` | Root | `/var/lib/spam` |

`--user` uruchomione przez roota wybiera prywatny zakres roota. Zwykły użytkownik może odczytać np. `spam list --system`, ale nie może zmieniać zakresu systemowego, nawet z `--dry-run`. Do operacji prywatnych potrzebny jest prawidłowy katalog domowy. W terminalu demonstracyjnym z `HOME=/` użyj zamiast tego własnego konta na dysku.

W obrębie zakresu każdy **profil** ma własny zestaw pakietów, zależności i historię. Wszystkie profile w tym samym zakresie korzystają ze wspólnej listy [[repozytoria|repozytoriów]]. Nazwy profili rozróżniają wielkość liter.

```sh
spam profile list
spam list
spam list --system
```

### Profil roboczy

Na zwykłym koncie utwórz profil o wolnej nazwie `praca`:

```sh
spam profile create praca
spam list --profile praca
spam env shell praca
```

Ostatnie polecenie uruchamia powłokę z programami profilu na początku `PATH`. `exit` przywraca poprzednią sesję. Przy zarządzaniu pakietami nadal wskazuj `--profile praca`. Profil `default` jest na stałe zintegrowany z systemem. W zakresie użytkownika jego programy są dostępne przez `~/.local/bin`.

> Opcja `--root KATALOG` wskazuje alternatywny katalog **stanu SPAM**. Nie instaluje systemu operacyjnego do podanego katalogu. `spam bootstrap` pozostaje projektem opisanym w `docs/spam/BOOTSTRAP.md`.

## Instalacja lokalna

Poniższy przykład zakłada, że w zaufanym katalogu masz archiwum `example.slpkg` zawierające pakiet `example` oraz zweryfikowany klucz publiczny jego wydawcy `publisher.pub`. Pliki nie są częścią obrazu. Do instalacji po nazwie zobacz [[repozytoria#instalacja-z-repozytorium|instalację z repozytorium]].

```sh
spam install ./example.slpkg --key ./publisher.pub --dry-run
spam install ./example.slpkg --key ./publisher.pub
spam info example
spam files example
spam verify example
```

Przeczytaj plan z pierwszego polecenia przed wykonaniem drugiego. `--key` przyjmuje klucz publiczny Ed25519: 32 bajty binarne albo 64 małe cyfry szesnastkowe z opcjonalnym końcowym LF. Plik powinien mieć jedno dowiązanie twarde, należeć do wywołującego lub roota, bez zapisu dla grupy i pozostałych. Ścieżka nie może przechodzić przez dowiązania symboliczne ani elementy `..`.

Jeżeli pakiet wymaga lokalnej biblioteki, dodaj `--with ./library.slpkg`. Możesz powtórzyć opcję. Wszystkie jawnie dostarczone archiwa, także niewybrane, są sprawdzane tym samym kluczem. SPAM nie przegląda automatycznie sąsiednich plików. `--with-optional` dołącza zależności opcjonalne.

### Sprawdzanie zależności

| Polecenie | Pytanie |
|---|---|
| `spam deps example` | Czego wymaga pakiet? |
| `spam rdeps example` | Które pakiety go potrzebują? |
| `spam graph example` | Jak wygląda graf zależności? |
| `spam owns bin/example` | Do kogo należy ścieżka w drzewie profilu? |
| `spam list --json` | Jak pobrać listę do dalszego przetwarzania? |

## Wersje

Kilka wersji tego samego pakietu może współistnieć. Poniższe polecenia zakładają, że `example` ma zainstalowane wersje z serii `1.2`, w tym `1.2.3`.

```sh
spam versions example --json
spam current example
spam use example@1.2
spam pin example@1.2.3
spam unpin example
```

`use` wybiera najnowszą pasującą zainstalowaną wersję jako domyślną. `pin` wybiera i przypina wskazaną wersję. `unpin` znosi przypięcie. Aby zachować dokładny zestaw wersji i archiwów całego profilu, użyj `spam lock`; `spam unlock` usuwa tę blokadę.

## Aktualizacja

```sh
spam update
spam outdated
spam upgrade --dry-run
```

`update` pobiera metadane. `outdated` i `upgrade` korzystają z wyniku ostatniego odświeżenia. Sprawdź proponowane instalacje, usunięcia i pozostawione wersje. Aby wykonać plan, użyj `spam upgrade` albo ogranicz operację do jednego pakietu przez `spam upgrade example`.

## Usuwanie

```sh
spam rdeps example
spam remove example --dry-run
```

Jeśli plan jest poprawny, wykonaj `spam remove example`. Do usunięcia konkretnej wersji dopisz `@1.2.3`. Przed usunięciem niepotrzebnych zależności zobacz `spam autoremove --dry-run`. `spam mark-explicit NAZWA` pozwala zachować program potrzebny niezależnie od innych pakietów. Zmiany zatwierdza osobne `spam autoremove`.

## Wycofanie zmian

```sh
spam history
spam rollback --dry-run
```

`spam rollback` tworzy nowy stan odpowiadający poprzedniemu. Powtórzenie bez argumentu może **cofnąć pierwsze wycofanie**. Aby wrócić kilka zmian wstecz, wybierz konkretny identyfikator `g-…` z `spam history` i podaj go jako argument `spam rollback`.

`spam clean --dry-run --yes` pokazuje plan usunięcia starszej historii. `spam clean --yes` zachowuje stan bieżący i trzy wcześniejsze. Nie odzyskasz w ten sposób miejsca zajmowanego przez wszystkie archiwa w `store`. Operacje na profilu nie przywracają osobistych plików użytkownika.

## Naprawa i przenoszenie

- `spam doctor` sprawdza m.in. profile, dowiązania, repozytoria i pamięć podręczną. `spam doctor --json` ułatwia zapis raportu.
- `spam check` może naprawiać stan. Zwykły użytkownik wykonujący `spam check --system` otrzyma kontrolę tylko do odczytu.
- `spam export ~/packages.txt` zapisuje listę jawnie instalowanych nazw i wersji. `spam import ~/packages.txt --profile praca` korzysta z dostępnych repozytoriów. Eksport nie zawiera samych archiwów.
- Gdy program jest na liście, ale powłoka go nie znajduje, sprawdź zakres, profil, `spam files NAZWA` i `printf '%s\n' "$PATH"`. Po zmianie wersji sprawdź `spam current NAZWA`.

Źródła: [dokumentacja klienta SPAM](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/spam/README.md) (Local CLI, Dependencies, Versions, Scopes and profiles, History, Upgrades), `docs/spam/BOOTSTRAP.md` w rewizji `bdd52d74`.

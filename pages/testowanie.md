# Testowanie

Testy projektu są podzielone na zestawy uruchamiane na hoście oraz w wirtualnej maszynie. Polecenia wykonuj w głównym katalogu repozytorium.

## Testy na hoście

`make check` obejmuje testy komponentów, analizę statyczną, audyt plików ELF i sprawdzenie powtarzalności kompilacji. Uruchamiaj je jako zwykły użytkownik.

Do sprawdzenia konkretnej zmiany wybierz mniejszy zestaw, np. `make slopsh-test` dla [[slopsh]].

## Testy w QEMU

`make run-tests` uruchamia zestawy w QEMU. Poszczególne scenariusze można też wykonać osobno:

- `make run-test-slopinit` — start usług i zamknięcie systemu.
- `make run-test-slopsh` — powłoka i narzędzia.
- `make run-test-stage6-system` — dwa uruchomienia z trwałym dyskiem.

Wymagania dotyczące obrazu jądra znajdziesz na stronie [[uruchamianie]].

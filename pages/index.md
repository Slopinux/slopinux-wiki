# Slopinux

Slopinux to eksperymentalna dystrybucja Linuksa dla x86-64. AI tworzy od zera jej podstawową przestrzeń użytkownika, w tym bibliotekę C, powłokę i menedżer pakietów.

## Pierwsze uruchomienie

Na **hoście** z Linuksem przygotuj [[budowanie#wymagania|narzędzia i jądro]]. W głównym katalogu [repozytorium Slopinuksa](https://github.com/Slopinux/slopinux) wykonaj:

```console
make check-env
make run
```

Gdy zobaczysz `slopsh$`, pracujesz już w **gościu**. Sprawdź `whoami`, `slopctl list` i `slopnet check`. Zakończ sesję poleceniem `slopctl poweroff`. Ten obraz działa w RAM i daje dostęp do konta root bez hasła.

## Wybór obrazu

| Chcę… | Od czego zacząć |
|---|---|
| Wypróbować powłokę i sieć | [[uruchamianie|Konsola QEMU]] — `make run` |
| Otworzyć pulpit z terminalem | [[slopgfx|Grafika]] — `make run-gfx` |
| Uruchomić system z ISO bez instalowania | [[live]] — `make live-iso` |
| Zachować konta i pliki po restarcie | [[instalacja|Instalacja na dysku wirtualnym]] — `make iso` |
| Znaleźć przyczynę błędu | [[diagnostyka]] — od budowania do logowania |

## Administracja

- [[slopuser|Konta i hasła]]: tworzenie użytkownika, blokada konta i kontrola baz.
- [[slopinit|Usługi]]: definicje, autostart, zależności i przeładowanie. [[sloplog|Dziennik]]: filtrowanie i rotacja.
- [[slopnet|Sieć]]: konfiguracja interfejsów, routing, DHCP i DNS.
- [[spam|Pakiety]]: profile, wersje i wycofywanie zmian. [[repozytoria|Repozytoria]]: zaufanie, metadane i wyszukiwanie.

## Korzystanie z systemu

[[slopsh]] opisuje edycję poleceń, historię i zadania w tle. W artykule [[skrypty]] znajdziesz przykłady przekierowań i obsługi błędów. [[slopbox]] zawiera zestaw poleceń do pracy z plikami, tekstem i procesami. Informacje o bieżącym systemie wyświetla [[slopfetch]].

## Dla programistów

[[architektura]] prowadzi od programu rozruchowego do pierwszego procesu i opisuje układ katalogów. Zobacz też [[sloplibc|bibliotekę C]], [[slopcc|kompilator C]], [[testowanie|zestawy testów]] oraz [[edycja|edycję wiki]].

Stan na 25 grudnia 2026 r. Wiki opisuje [kod systemu z rewizji 1a2d7274](https://github.com/Slopinux/slopinux/tree/1a2d727409d21820f6753cc6bee67eb63fe8d572) z uzupełnieniami dokumentacji do `bdd52d74`. Projekt jest w fazie rozwoju. Instrukcja instalacji dotyczy odizolowanej maszyny wirtualnej. Ścieżki `docs/`, `scripts/` i `config/` w artykułach odnoszą się do repozytorium systemu.

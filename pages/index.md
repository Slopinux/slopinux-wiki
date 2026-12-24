# Slopinux

Slopinux to eksperymentalna dystrybucja Linuksa. AI tworzy od zera całą podstawową przestrzeń użytkownika, od biblioteki C po powłokę i menedżer pakietów.

## Szybki start

Aby zbudować system i uruchomić go w QEMU, w katalogu repozytorium wykonaj:

```console
make check-env
make
make run
```

Zobacz też: [[budowanie#wymagania|wymagania i narzędzia]] oraz [[uruchamianie|tryby uruchamiania]].

## Komponenty systemu

| Komponent | Opis |
|---|---|
| [[sloplibc]] | Biblioteka standardowa C i wywołania systemowe |
| [[slopinit]] | Pierwszy proces systemu (PID 1) i zarządzanie usługami |
| [[slopsh]] | Interaktywna powłoka i język skryptowy |
| [[slopbox]] | Podstawowe narzędzia wiersza poleceń |
| [[spam]] | Menedżer pakietów Slopinuksa |
| [[slopnet]] | Konfiguracja sieci i diagnostyka połączeń |

## Dokumentacja

[[architektura]] opisuje drogę od startu jądra do pierwszego polecenia w powłoce. Przy pracy nad projektem przydadzą się też [[testowanie|przewodnik po testach]] i [[edycja|zasady edycji wiki]].

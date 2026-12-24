# SPAM

SPAM (Slop PAckage Manager) zarządza pakietami `.slpkg`, ich zależnościami oraz profilami użytkowników i systemu.

## Pakiety w profilu

W systemie z zainstalowanym SPAM polecenie `spam list` pokazuje pakiety bieżącego profilu. Aby przetworzyć wynik w skrypcie, użyj `spam list --json`.

## Repozytoria

Jeżeli masz już skonfigurowane repozytorium, możesz wyświetlić jego wpis i przeszukać lokalne metadane:

```sh
spam repo list
spam search editor
```

Przy problemach z połączeniem sprawdź [[slopnet#interfejsy|interfejsy sieciowe]].

## Wersje

W profilu może istnieć kilka wersji jednego pakietu. Polecenie `spam versions NAZWA` pokazuje wersje i aliasy. Szczegóły konfiguracji i podpisywania pakietów opisuje `docs/spam/README.md`.

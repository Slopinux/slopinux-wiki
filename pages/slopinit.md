# slopinit

slopinit to proces o PID 1. Montuje systemy plików potrzebne do startu, wczytuje definicje usług, uruchamia je w kolejności zależności i nadzoruje ich procesy. Do sterowania służy `slopctl`.

[[#stan-usług]] · [[#własna-usługa]] · [[#format-definicji]] · [[#zależności]] · [[#przeładowanie]]

## Stan usług

W gościu, jako **root**, wykonaj:

```sh
slopctl list
slopctl status logger
```

Wynik `list` zawiera nazwę, stan, informację o autostarcie, PID i opis. `status` zwraca pola `name`, `state`, `enabled`, `pid`, `exit` i `description`. `pid=0` oznacza brak działającego procesu usługi. Przy zadaniu jednorazowym oczekiwanym wynikiem jest `state=exited` i `exit=0`.

| Polecenie | Skutek |
|---|---|
| `slopctl start NAZWA` | Uruchamia usługę w bieżącym systemie |
| `slopctl stop NAZWA` | Zatrzymuje usługę i jej grupę procesów |
| `slopctl restart NAZWA` | Zatrzymuje i ponownie uruchamia usługę |
| `slopctl enable NAZWA` | Włącza autostart |
| `slopctl enable --now NAZWA` | Włącza autostart i uruchamia usługę |
| `slopctl disable NAZWA` | Usuwa wpis autostartu; do natychmiastowego zatrzymania użyj też `stop` |
| `slopctl reload` | Ponownie odczytuje definicje i stosuje zmiany |
| `slopctl poweroff`, `slopctl reboot` | Zamyka system lub zleca ponowny rozruch |

Klient łączy się z `/run/slop/control.sock` (tryb `0600`). W oknie graficznym działającym jako zwykły użytkownik odmowa dostępu jest spodziewana. Sprawdź `id`. Nie zmieniaj uprawnień gniazda w celu obejścia odmowy.

## Własna usługa

Poniższy przykład można w całości wykonać w świeżej sesji [[uruchamianie|make run]]. Usługa zapisze jeden wiersz w dzienniku i zakończy pracę. Jeśli plik `proba.conf` już istnieje, wybierz inną nazwę.

```sh
cat > /etc/slop/services/available/proba.conf <<'EOF'
description = Proba dziennika
exec = /bin/echo
arg = wiki-ok
type = oneshot
restart = no
after = logger
console = no
EOF
slopctl reload
slopctl enable --now proba
slopctl status proba
sloplog -u proba -n 5
```

Pierwsze `reload` rejestruje definicję. `proba` może pojawić się z wynikiem `unchanged`, ponieważ nie ma jeszcze wpisu autostartu. Po `enable --now` oczekuj:

```text
name=proba
state=exited
enabled=yes
pid=0
exit=0
description=Proba dziennika
```

W [[sloplog|dzienniku]] powinien pojawić się wpis `proba[PID]: wiki-ok`. Po próbie usuń tylko utworzoną definicję:

```sh
slopctl disable proba
slopctl stop proba
rm /etc/slop/services/available/proba.conf
slopctl reload
```

## Format definicji

Plik `/etc/slop/services/available/NAZWA.conf` zawiera po jednym `klucz = wartość` w wierszu. Puste wiersze i komentarze rozpoczynające się od `#` są pomijane. Do `slopctl` przekazuje się nazwę bez `.conf`. Autostart wskazuje dowiązanie `enabled/NAZWA.conf` do `../available/NAZWA.conf`.

`exec` to ścieżka do programu. Każde `arg` jest jednym argumentem. Powłoka nie interpretuje automatycznie potoków, zmiennych ani przekierowań. Do wykonania skryptu podaj `exec = /bin/slopsh`, a następnie `arg = /ścieżka/do/skryptu`. Używaj plików, których nie mogą zmieniać inni użytkownicy.

| Typ | Kiedy start jest zakończony | Limit |
|---|---|---|
| `simple` | Po uruchomieniu procesu; powinien pozostać na pierwszym planie | Bez oczekiwania na gotowość aplikacji |
| `oneshot` | Gdy program zakończy się kodem 0 | `start_timeout` domyślnie 30 s, `0` wyłącza limit |
| `notify` | Po `READY=1` z sesji usługi na gnieździe `NOTIFY_SOCKET` | `ready_timeout` od 1 do 3600 s, domyślnie 30 s |

- `restart = no`, `on-failure` lub `always`. Dla `oneshot` dopuszczalne jest tylko `no`. `restart_delay` określa początkowe opóźnienie w sekundach. Kolejne szybkie awarie wydłużają przerwę.
- `stop_timeout` określa czas między SIGTERM i wymuszonym SIGKILL. Domyślnie 5 s.
- `workdir` wymaga ścieżki bezwzględnej. `user` wybiera konto, `group` można podać razem z `user`. Dla własnego długotrwałego procesu wybierz [[slopuser|osobne konto]] o minimalnych uprawnieniach.
- `console = no` kieruje wyjście do dziennika, `yes` dodatkowo na konsolę. `interactive` przypisuje terminal bezpośrednio procesowi typu `simple`. Taka sesja nie trafia do dziennika. `tty` wybiera `tty1`–`tty63` lub `ttyS0`–`ttyS3` dla sesji interaktywnej.

## Zależności

`after = logger network` ustala kolejność. `requires = network` dodatkowo uzależnia start od powodzenia `network`. Gdy wymagana usługa przestanie działać i nie zostanie przywrócona, slopinit zatrzyma zależne usługi, zaczynając od tych najbardziej oddalonych w łańcuchu.

W `make run` jednostka `network` wymaga `modules`, a `shell` ma tylko `after = logger network`. Dlatego nawet po błędzie konfiguracji sieci można otworzyć konsolę i zbadać `slopctl status modules`, `slopctl status network` oraz `sloplog -u network`.

## Przeładowanie

Pełne `slopctl reload` wykrywa nowe jednostki, uruchamia nowo włączone, zatrzymuje usunięte lub wyłączone i restartuje działające jednostki ze zmienioną definicją. Wypisuje przy każdej `started`, `stopped`, `restarted`, `unchanged` lub `failed`. Wariant `slopctl reload NAZWA` działa dla znanej, włączonej jednostki. Po zmianie samego pliku konfiguracji programu zwykle potrzebny jest restart tego programu.

> Przed zmianą `shell` lub `getty` zapewnij sobie drugą konsolę. Restart jednostki, w której pracujesz, może przerwać sesję. W obrazach RAM wszelkie zmiany definicji znikną po wyłączeniu.

Źródła: [architektura usług, §6](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/ARCHITECTURE.md), [parser jednostek](https://github.com/Slopinux/slopinux/blob/1a2d7274/slopinit/service.c), `slopinit/control.c`, `config/slop/services-run/`.

# Diagnostyka

Zacznij od ustalenia, gdzie pojawił się pierwszy błąd: podczas budowania, przed startem jądra, w trakcie rozruchu czy już w sesji użytkownika. Ostatni wiersz `make: *** … Error 1` zwykle informuje tylko o przerwaniu celu.

## Spis objawów

| Objaw | Przejdź do |
|---|---|
| `MISSING`, `WRONG VERSION`, brak `modules.dep` | [[#budowanie]] |
| Czarny ekran, brak konsoli, błąd akceleratora | [[#rozruch]] |
| Instalator odmawia zapisu | [[instalacja#błędy-instalacji]] |
| `Login incorrect` | [[slopuser#login-incorrect]] |
| `command not found` lub status 127 | [[#brak-polecenia]] |
| Usługa ma stan `exited`, nie widać logów | [[#usługi-i-dziennik]] |
| DNS, ICMP lub HTTPS nie działa | [[#sieć-i-pakiety]] |
| Po ponownym starcie brakuje plików | [[#utrata-zmian]] |

## Budowanie

Na hoście uruchom `make check-env` w katalogu źródeł **systemu**. W katalogu wiki `make` buduje dokumentację. Jeśli kontrola zgłasza brak plików statycznych, sprawdź, czy kompilator potrafi wskazać ich pełne ścieżki:

```sh
gcc -static -print-file-name=crt1.o
gcc -static -print-file-name=libc.a
gcc -static -print-file-name=libgcc.a
```

Wynik równy samej nazwie pliku oznacza, że GCC go nie znalazł. Te pliki służą do kontroli działania audytu. Przy błędzie `WRONG VERSION` porównaj `rustc --version` i `clippy-driver --version`. W przypadku modułów sprawdź [[budowanie#jądro-i-moduły|wersję jądra wskazanego przez KERNEL]].

`SlopBoot revision mismatched or unverifiable` dotyczy obrazów UEFI. Porównaj `git ls-tree HEAD -- slopboot` i `git -C slopboot rev-parse HEAD`. Po zabezpieczeniu zmian w submodule wykonaj [[budowanie#slopboot|synchronizację]].

## Rozruch

1. Na hoście wykonaj `make run-test`. To krótka próba jądra i minimalnego obrazu. Jeżeli problem dotyczy KVM, porównaj `make run-test QEMU_ACCEL=tcg`.
2. Jeśli test przeszedł, uruchom `make run`. Odszukaj `slopinit: boot (pid 1)`. Jego brak kieruje uwagę na jądro, konsolę szeregową i `/init`.
3. Gdy widać `boot complete`, ale nie ma monitu, sprawdź [[uruchamianie#warianty-uruchomienia|wybrany terminal]]. Dla `run-vga` kliknij okno QEMU. Dla `run-gfx` pierwsze polecenie wykonaj na konsoli szeregowej.
4. W UEFI sprawdź firmware, rodzaj obrazu i kolejność rozruchu. W SlopBoot użyj `V` do pokazania komunikatów jądra. Brak menu w `make run` jest prawidłowy.

Przy ponawianiu testu z innym jądrem podawaj `KERNEL=...` w każdym poleceniu. Wynik minimalnego testu nie potwierdza jeszcze obecności sterowników sieci, dysku lub grafiki.

## Brak polecenia

W gościu wykonaj:

```sh
id
printf '%s\n' "$PATH"
ls /bin
slopbox --help
```

Jeśli narzędzie występuje na liście `slopbox`, spróbuj `slopbox NAZWA`. Gdy działa `/bin/NAZWA`, lecz samo `NAZWA` nie działa, sprawdź `PATH`. Jeśli brakuje `spam` i `slopuser`, najpierw ustal, czy korzystasz z [[uruchamianie#co-zawiera-obraz|właściwego obrazu]]. W przypadku programu zainstalowanego przez SPAM porównaj zakres, profil i `spam files NAZWA`.

## Usługi i dziennik

W konsoli roota:

```sh
slopctl list
slopctl status logger
sloplog -u slopinit -n 20
```

Dla `oneshot` para `state=exited` i `exit=0` oznacza powodzenie. Jeśli usługa typu `simple` znika, sprawdź `exec`, `workdir`, konto oraz to, czy program nie kończy pracy od razu. Przy `notify` sprawdź termin zgłoszenia gotowości. Dla obu typów zbadaj najpierw jednostki wymienione w `requires`.

Przy odmowie dostępu do gniazda sprawdź UID: demonstracyjny terminal graficzny ma inne uprawnienia niż powłoka szeregowa. Wpisy jądra i konsoli interaktywnej mają [[sloplog#gdzie-szukać-komunikatu|inne źródła]].

## Sieć i pakiety

Najpierw `slopnet check`, potem `slopnet route`, `slopnet lookup NAZWA` i `slopnet connect -W 5 NAZWA 443`. Podstaw nazwę hosta bez schematu URL. Sukces na jednym etapie nie gwarantuje następnego. Przy sprawnym TCP przejdź do [[repozytoria#diagnostyka|certyfikatów i podpisanych metadanych]]. W razie problemu z lokalnym stanem profilu zacznij od `spam doctor`.

## Utrata zmian

`make run`, `make run-login`, `make run-gfx` i Live korzystają z RAM. Przy systemie na dysku sprawdź `cat /proc/mounts`: oczekiwanym źródłem `/` po instalacji jest partycja ext4 na `vda2`. Porównaj ścieżkę `file=` w poleceniu QEMU z zapisaną lokalizacją maszyny. `/tmp` pozostaje katalogiem tymczasowym.

## Zgłaszanie błędów

Zapisz wynik `git rev-parse HEAD` na hoście, dokładny cel `make`, ścieżkę `KERNEL`, tryb KVM lub TCG, `uname -r` gościa, pierwszy błąd i najkrótszą sekwencję kroków od świeżego startu. Dołącz odpowiedni [[testowanie#raporty|fragment raportu]]. Przed publikacją usuń prywatne ścieżki, hasła, tokeny i dane użytkowników. Nie dołączaj `/etc/shadow`, kluczy prywatnych ani całego dysku.

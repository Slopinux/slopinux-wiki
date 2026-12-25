# Użytkownicy i logowanie

Do zarządzania kontami służą `slopuser` oraz `passwd`. Najwygodniej ćwiczyć na kopii [[instalacja|dysku wirtualnego]]. Zmiany w Live znikają po wyłączeniu; w `make run` narzędzie `slopuser` nie jest zainstalowane.

[[#tworzenie-konta]] · [[#zmiana-hasła-i-blokada]] · [[#login-incorrect]] · [[#kontrola-i-naprawa]] · [[#tryb-ratunkowy]]

## Sesja użytkownika

`getty` przygotowuje terminal, `login` sprawdza konto i hasło, ustawia grupy i identyfikatory, przechodzi do katalogu domowego i uruchamia powłokę użytkownika. Po zalogowaniu sprawdź:

```sh
id
whoami
pwd
printf '%s\n' "$HOME" "$SHELL" "$PATH"
```

`exit` kończy sesję i przywraca monit logowania. `make run-login` służy do prób z publicznymi kontami testowymi. Nie używaj danych tych kont we własnym systemie. [[instalacja#pierwszy-rozruch|Pierwszy start dysku]] prosi o ustanowienie nowych haseł.

## Tworzenie konta

W konsoli roota na dysku z wolną nazwą `ewa`:

```sh
slopuser check
slopuser add ewa
slopuser passwd ewa
slopuser check
```

`add` dobiera UID i GID, zakłada konto z katalogiem `/home/ewa`, powłoką `/bin/slopsh` i początkowo zablokowanym hasłem. Sprawdź wcześniej, czy pod tą nazwą nie pozostał cudzy katalog domowy. `slopuser passwd ewa` prosi o wpisanie i potwierdzenie nowego hasła. Hasła podawaj wyłącznie na monit.

Wariant `slopuser add ewa 1100 1100` jawnie wybiera oba identyfikatory. Przed przydziałem upewnij się, że nie należą do innych kont i że na dysku nie ma pozostawionych plików z tym UID. Nazwy i identyfikatory grup sprawdzisz przez `cat /etc/group`.

## Zmiana hasła i blokada

| Polecenie | Kto i w jakim celu |
|---|---|
| `passwd` | Zalogowany użytkownik: podaje bieżące hasło, następnie dwukrotnie nowe |
| `passwd ewa` | Root: ustawia hasło wskazanego konta |
| `slopuser lock ewa` | Root: blokuje uwierzytelnianie hasłem |
| `slopuser unlock ewa` | Root: usuwa blokadę konta z ustawionym hasłem |
| `slopuser groupadd zespol` | Root: tworzy grupę; opcjonalny drugi argument to GID |
| `slopuser groupdel zespol` | Root: usuwa grupę, jeżeli nie jest podstawową grupą użytkownika |
| `slopuser del ewa` | Root: usuwa konto; wcześniej sprawdź procesy i zabezpiecz dane |

Blokada logowania nie kończy trwających sesji. Po zmianie danych konta użytkownik powinien zalogować się ponownie. Dla usług z `user = ewa` sprawdź też [[slopinit#przeładowanie|przeładowanie definicji]], ponieważ PID 1 odczytuje tożsamość przy wczytywaniu usługi.

Przy zmianie hasła przez zwykłego użytkownika `passwd` ogranicza próby podania starego hasła. Po pięciu niepowodzeniach zaczyna się przerwa: 30 s, przy kolejnych niepowodzeniach 60 s, 2 min, 4 min, do 5 min. Licznik zeruje się m.in. po 15 minutach bez błędów. Ten mechanizm nie dotyczy roota ani logowania na konsoli.

## Login incorrect

Komunikat celowo nie zdradza, czy istnieje konto. Po błędnym uwierzytelnieniu `login` czeka dwie sekundy. Sprawdź układ klawiatury, nazwę i stan konta. Z innej sesji roota sprawdź `sloplog -u login -n 20`.

Jeżeli naraz przestało działać kilka kont, sprawdź bazę. Pojedynczy błędny wiersz może unieważnić odczyt całego pliku.

## Kontrola i naprawa

`slopuser check` powinno zakończyć się kodem 0 i komunikatem `slopuser: check: passwd, group and shadow are valid`. Przy problemie wypisuje plik, numer wiersza i przyczynę. Kod `1` oznacza niepowodzenie, `2` błędne wywołanie.

| Plik | Przeznaczenie | Typowe uprawnienia |
|---|---|---|
| `/etc/passwd` | Nazwy, UID, GID, katalogi i powłoki | `0644`, root |
| `/etc/group` | Grupy i członkostwo | `0644`, root |
| `/etc/shadow` | Dane uwierzytelniania i ważność haseł | `0600`, root |

Uprzywilejowany odczyt wymaga m.in. pojedynczego dowiązania twardego i braku zapisu dla grupy i innych. Nie publikuj zawartości `shadow`. Do oceny metadanych wystarczy `ls -l /etc/shadow`.

Gdy kontrola zgłasza przerwaną operację albo pozostawione pliki tymczasowe, po zabezpieczeniu dysku użyj `slopuser repair`, a potem ponownie `slopuser check`. `repair` kończy zapisaną transakcję i porządkuje jej pozostałości. Nie odtworzy dowolnego uszkodzonego wiersza ani hasła. Stan prób w `/etc/.slopuser.attempts` jest osobny i nie podlega tej kontroli.

### Tryb ratunkowy

Jeśli nikt nie może się zalogować, administrator z dostępem do prywatnej konsoli może jednorazowo dodać parametr jądra `slop.rescue` w konfiguracji rozruchowej. Dotyczy to systemu, w którym `/init` jest już programem slopinit. Zachowaj istniejące parametry wskazujące system plików. Menu SlopBoot nie udostępnia edytora wiersza poleceń.

Powłoka ratunkowa działa jako root bez uwierzytelnienia, przed odczytem definicji usług. Uruchom `slopuser check`, usuń ustaloną przyczynę lub przywróć poprawne pliki z kopii. Po pomyślnej kontroli `exit` kontynuuje start. Usuń parametr przed następnym rozruchem. Nie zostawiaj go w stałej konfiguracji.

Źródła: [kod obsługi kont](https://github.com/Slopinux/slopinux/tree/1a2d7274/slopuser), [zasady bezpieczeństwa, §9](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/ARCHITECTURE.md), `scripts/tests/login-console-test.py`.

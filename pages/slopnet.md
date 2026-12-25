# slopnet

`slopnet` wyświetla i zmienia stan interfejsów, adresów i tras. Zawiera też klienta DHCPv4, narzędzia DNS oraz testy ICMP i TCP. Poniższe polecenia wykonuj **w gościu**. Do zmiany konfiguracji potrzebne są uprawnienia administratora.

[[#szybka-kontrola]] · [[#konfiguracja-statyczna]] · [[#dhcp]] · [[#dns]] · [[#diagnostyka-połączenia]]

## Szybka kontrola

Po [[uruchamianie#pierwsza-sesja|make run]] system włącza kartę virtio w sieci użytkownika QEMU. Sprawdź:

```sh
slopnet check
slopnet link
slopnet addr
slopnet route
```

Typowy pierwszy wiersz dla obrazu deweloperskiego:

```text
links=1/1 addresses=1 default=inet nameservers=1 result=ok
```

W `links` licznik oznacza włączone interfejsy z nośną, a mianownik wszystkie interfejsy. Oba pomijają `lo`. `addresses` liczy adresy globalne i o zakresie `site`. `default` wskazuje rodziny domyślnych tras. `nameservers` pochodzi z `/etc/resolv.conf`. `result=ok` opisuje stan lokalny. Serwer DNS lub zdalny host wciąż może być niedostępny.

`result=problem` i `missing=` wskazują brakujący element: `link`, `address`, `default-route` lub `nameserver`. Polecenia `slopnet` zwracają `0` przy powodzeniu, `1` przy niepowodzeniu i `2` przy błędzie składni.

## Konfiguracja statyczna

Dla każdego interfejsu utwórz plik `/etc/slop/slopnet/NAZWA.conf`. Nazwę odczytaj z `slopnet link`. Poniższe ustawienia dotyczą **wyłącznie domyślnej sieci NAT QEMU**. W `make run` plik `eth0.conf` już istnieje.

```ini
address = 10.0.2.15/24
gateway = 10.0.2.2
nameserver = 10.0.2.3
```

Sprawdź plan przed zastosowaniem:

```sh
slopnet up -n
```

```text
link lo up
link eth0 up
addr add 10.0.2.15/24 dev eth0
route add default via 10.0.2.2 dev eth0
nameserver 10.0.2.3
```

`slopnet up` czyta wszystkie pliki, włącza `lo` i wybrane interfejsy, dodaje adresy i trasy oraz zapisuje skonfigurowane serwery DNS. Przy powodzeniu nie wypisuje komunikatu. Ponowne zastosowanie tej samej konfiguracji jest dozwolone. Usunięcie wiersza z pliku nie służy do kasowania istniejącej trasy.

### Zasady pliku

- `method = static` jest domyślne. `address` wymaga długości prefiksu; można podać do ośmiu adresów IPv4 lub IPv6 na interfejs.
- `gateway` występuje najwyżej raz dla każdej rodziny. Łącznie we wszystkich plikach można podać trzy wpisy `nameserver`.
- Własne komentarze umieszczaj na osobnych wierszach zaczynających się od `#`. Znak `#` po `=` jest częścią wartości.
- Plik musi być zwykłym plikiem, bez dowiązania symbolicznego. Przy uruchomieniu jako root musi należeć do roota i nie może pozwalać na zapis grupie ani innym. Limit: 4096 bajtów na wiersz, 65535 bajtów na plik.
- Do sprawdzenia innego katalogu bez zastosowania zmian użyj `slopnet up -n -d KATALOG`. Błąd składni zatrzyma konfigurację przed zmianami w jądrze.

### Zmiana tymczasowa

Przykład na **odizolowanej maszynie testowej**, na której `eth0` istnieje, a podany adres jest wolny. Dodaj drugi adres, sprawdź wynik, po czym usuń dokładnie ten sam adres:

```sh
slopnet addr add 192.0.2.15/24 dev eth0
slopnet addr show eth0
slopnet addr del 192.0.2.15/24 dev eth0
```

Te polecenia zmieniają stan jądra, pozostawiając pliki `.conf` bez zmian. Nie wyłączaj interfejsu, z którego korzysta bieżąca sesja zdalna.

## DHCP

Własny obraz z serwerem DHCPv4 w sieci może użyć pliku interfejsu z `method = dhcp`. Usuń z niego statyczne `address` i `gateway`. `slopnet up` przygotowuje interfejs; utrzymanie dzierżawy wymaga osobnego procesu `slopnet dhcp eth0`. Bez argumentu klient wybiera jedyny interfejs z `method = dhcp`.

Proces pozostaje na pierwszym planie. W obrazie testowym nadzoruje go jednostka typu `simple` z `restart = always`. Wzór znajduje się w `config/slop/services-net-dhcp/available/`. Nie uruchamiaj drugiego klienta równolegle. Do przetestowania kompletnego scenariusza na hoście użyj `make run-test-slopnet-dhcp`.

Przy uzyskaniu dzierżawy oczekuj `bound ADRES/PREFIKS`. Jeśli serwer dostarcza opcję 6, klient zastępuje DNS. Po wygaśnięciu, NAK lub prawidłowym zakończeniu klient usuwa trasę i adres dzierżawy oraz przywraca skonfigurowane DNS, jeżeli je zastępował. `SIGKILL` uniemożliwia porządkowanie. Po awarii porównaj `addr`, `route` i `resolv.conf` z plikami konfiguracji.

## DNS

`slopnet lookup` sprawdza kolejno zapis numeryczny adresu, `/etc/hosts` i DNS. Format wiersza hosts to `ADRES NAZWA ALIAS`. Jeżeli nazwa jest lokalna, resolver nie pyta serwera DNS. Aby oddzielić IPv4 od IPv6, użyj `lookup -4` lub `lookup -6`.

`/etc/resolv.conf` przyjmuje do trzech wpisów `nameserver ADRES`. Obsługuje `options timeout:N` (1–30 s, domyślnie 5) i `attempts:N` (1–5, domyślnie 2). `search` i `domain` są ignorowane. Zmiany ręczne mogą zostać zastąpione przez `slopnet up` lub DHCP.

## Diagnostyka połączenia

Wykonuj kroki po kolei. Dwa ostatnie wymagają dostępu do zewnętrznej sieci.

```sh
slopnet ping -c 1 127.0.0.1
slopnet route
slopnet lookup -4 www.kernel.org
slopnet connect -W 5 www.kernel.org 443
```

1. `1 sent, 1 received` potwierdza lokalną pętlę zwrotną. Jeśli nie ma `eth0`, sprawdź `slopctl status modules` i [[budowanie#jądro-i-moduły|zgodność modułów]].
2. W `make run` oczekuj trasy `inet default via=10.0.2.2 dev=eth0`. Przy jej braku sprawdź `slopctl status network` oraz `slopnet up -n`.
3. Do `lookup` podaj samą nazwę hosta, bez `https://` i ukośnika. `no nameservers configured` oznacza brak serwerów, `no reply from the nameservers` brak odpowiedzi, a `no such name` brak takiej nazwy.
4. `connected to … port 443` na stderr potwierdza TCP. `connect` może następnie czekać na dane do wyczerpania limitu. Nie negocjuje TLS, więc nie sprawdza certyfikatu [[repozytoria|repozytorium HTTPS]].

ICMP do Internetu może być filtrowane niezależnie od TCP. `ping` wybiera pierwszy rozwiązany adres i zwraca sukces po choć jednej odpowiedzi. `connect` może próbować kolejnych adresów w ramach wspólnego limitu czasu.

Źródła: [pełna składnia slopnet](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/slopnet/README.md), `config/slop/run/etc/slop/slopnet/eth0.conf`, `config/slop/services-run/available/network.conf`.

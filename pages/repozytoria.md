# Repozytoria SPAM

Repozytorium dostarcza metadane, archiwa i ewentualnie przepisy budowania. Ten artykuł dotyczy klienta [[spam]]. Podczas całej procedury używaj tego samego konta i [[spam#zakres-i-profil|zakresu]].

## Przed dodaniem źródła

1. Sprawdź `spam repo list`. Repozytoria są używane w kolejności dodania. Pierwsze, które zawiera nazwę pakietu, rozstrzyga wybór źródła dla tej nazwy. Późniejsze może zawierać nowszą wersję i nadal nie zostać wybrane.
2. Uzyskaj od operatora pełny odcisk SHA-256 metadanych `root` wersji 1 i potwierdź go niezależnym, zaufanym kanałem. Nie myl go z sumą archiwum `.slpkg` ani kluczem wydawcy pakietu.
3. Dla HTTPS przygotuj plik PEM z właściwym certyfikatem CA. Slopinux nie dostarcza domyślnego zestawu CA. Sprawdź zegar (`date`) oraz [[slopnet#diagnostyka-połączenia|DNS i połączenie TCP]].

> Przykładowy dysk i Live w tej wiki startują z `-nic none`. Do pobierania przez sieć potrzebujesz obrazu zawierającego jednocześnie `spam`, działający sterownik karty, konfigurację sieci i plik CA w gościu. Samo dodanie karty QEMU nie dostarcza pliku CA.

## Źródło lokalne

Poniższe polecenie jest wzorem. Zastąp `ODCISK` pełnymi 64 cyframi szesnastkowymi. Katalog musi zawierać opublikowane repozytorium z metadanymi. Do instalacji pojedynczego archiwum użyj [[spam#instalacja-lokalna|instalacji lokalnej]].

```sh
spam repo add lokalne /srv/pakiety --root-sha256 ODCISK
spam repo list
spam repo update lokalne
```

Podaj bezwzględną ścieżkę bez elementów `.` i `..`. Repozytoria są wspólne dla profili jednego zakresu. Można zarejestrować do 16 źródeł na zakres.

## Źródło HTTPS

Przykład dotyczy kanału testowego `dev`. Przed użyciem sprawdź aktualność adresu, odcisku i certyfikatu u operatora. W `docs/spam/LIVE-REPO.md` w rewizji opisanej na stronie głównej podano:

```text
https://spam.piwo.ovh/dev
c0254defa77f37ade7dad314b0b9c920fba4cd34678e47c3a66a501711fb5fc1
```

Jeśli potwierdzony odcisk się zgadza, a odpowiedni certyfikat CA masz już w `~/gts-root-r4.pem`, na zwykłym koncie możesz wykonać:

```sh
odcisk=c0254defa77f37ade7dad314b0b9c920fba4cd34678e47c3a66a501711fb5fc1
spam repo add dev https://spam.piwo.ovh/dev --root-sha256 "$odcisk" --ca ~/gts-root-r4.pem
spam repo list
```

Plik CA musi być zwykłym plikiem do 4 MiB, mieć pojedyncze dowiązanie twarde, należeć do wywołującego lub roota i być chroniony przed zapisem innych użytkowników. Ścieżka nie może zawierać dowiązań symbolicznych. Serwer musi obsłużyć TLS 1.3 i wynegocjować `http/1.1` przez ALPN.

Pierwsze odświeżenie odbywa się już przy `repo add`. Po sukcesie SPAM przechowuje własną kopię CA. Zastąpienie oryginału nie zmienia tej kopii. Do świadomej zmiany użyj `spam repo set-ca dev PLIK` po sprawdzeniu nowego certyfikatu.

## Instalacja z repozytorium

```sh
spam update
spam search slophello
spam info slophello
spam install slophello --dry-run
```

Po sprawdzeniu źródła i wersji użyj `spam install slophello`, następnie `spam verify slophello` oraz `spam files slophello`. W spisie kanału `dev` z 22 grudnia 2026 r. były `slophello` i [[slopcc]]. To informacja historyczna; bieżącą dostępność pokaże `spam search` po pomyślnym `update`. Dawny kanał `main` wycofano.

## Usunięcie źródła

`spam repo remove dev` wyłącza źródło, pozostawiając zainstalowane pakiety i zapamiętany stan zaufania. Ponowne dodanie tego samego źródła może kontynuować sprawdzanie od ostatnio zaufanego stanu.

> `spam repo remove --forget dev` usuwa także historię zaufania. Kolejna rejestracja zaczyna od początku. Nie używaj tej opcji jako sposobu na ominięcie błędu cofnięcia wersji lub wygaśnięcia metadanych.

## Diagnostyka

| Objaw | Postępowanie |
|---|---|
| Brak źródła po zalogowaniu jako inna osoba | Porównaj zakres użytkownika i systemowy |
| TCP działa, HTTPS odmawia połączenia | Sprawdź nazwę hosta, czas, CA, TLS 1.3 i ALPN; nie wyłączaj weryfikacji |
| Metadane wygasły | Sprawdź zegar i `spam repo update dev`. Jeżeli operator nie odnowił podpisów, wstrzymaj instalację |
| Nie ma oczekiwanej wersji | Sprawdź pierwszeństwo źródeł, `spam repo list`, `spam info` oraz przypięcia w profilu |
| Pakiet widoczny, brak polecenia | Porównaj `spam files NAZWA`, aktywny profil i `PATH` |

Źródła: [opis kanałów testowych](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/spam/LIVE-REPO.md), `docs/spam/README.md` (Repository commands, HTTPS repositories), `docs/sloptls/README.md`. Implementacje kryptograficzne projektu nie przeszły niezależnego audytu.

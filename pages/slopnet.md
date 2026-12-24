# slopnet

Narzędzie do konfiguracji sieci i sprawdzania połączeń w Slopinuksie. Domyślna [[uruchamianie#konsola-szeregowa|sesja QEMU]] udostępnia gościowi wirtualną kartę sieciową.

## Interfejsy

W konsoli gościa sprawdź kolejno stan interfejsów, adresy i tablicę routingu:

```sh
slopnet link
slopnet addr
slopnet route
```

## Diagnostyka

`slopnet ping -c 3 127.0.0.1` wysyła trzy żądania ICMP przez interfejs pętli zwrotnej. Taki test działa lokalnie i nie potwierdza dostępu do Internetu.

`slopnet connect HOST PORT` sprawdza możliwość nawiązania połączenia TCP. Przydaje się podczas diagnozowania dostępu do [[spam#repozytoria|repozytoriów pakietów]].

# Architektura

Jądro Linux udostępnia interfejs wywołań systemowych x86_64. W podstawowym obrazie wszystkie programy działające nad tym interfejsem są częścią Slopinuksa.

## Od jądra do powłoki

1. W trybie `make run` QEMU ładuje jądro i archiwum `initramfs`.
2. Jądro uruchamia `/init`, czyli [[slopinit]], z identyfikatorem procesu 1.
3. Menedżer usług montuje systemy plików i uruchamia usługi z `/etc/slop/services`.
4. Usługa `shell` otwiera [[slopsh]] na konsoli szeregowej.

## Wykonywanie poleceń

Po wpisaniu `ls /` powłoka uruchamia program z zestawu [[slopbox]]. Kod biblioteki [[sloplibc]] pośredniczy w odczycie katalogu i wypisywaniu nazw na konsoli.

## Dane trwałe

Domyślna sesja `make run` pracuje w pamięci. Osobny obraz dysku z systemem plików ext4 służy do [[testowanie#testy-w-qemu|testowania]] zachowania plików, kont i dziennika między uruchomieniami.

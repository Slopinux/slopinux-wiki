# sloplibc

Biblioteka C Slopinuksa dostarcza kod startowy programów, obsługę pamięci, operacje na napisach i plikach oraz dostęp do wywołań systemowych Linuksa.

## Od programu do jądra

Programy w C są kompilowane w trybie `freestanding` i linkowane statycznie. Nawet proste kopiowanie struktury może wymagać `memcpy`. Tę funkcję zapewnia sloplibc.

Interfejs niskiego poziomu zwraca przy błędzie ujemny numer `errno`. Konwencje poszczególnych warstw opisuje `docs/ARCHITECTURE.md`.

## Testy

W głównym katalogu projektu uruchom testy biblioteki na hoście lub w QEMU:

```sh
make libc-test-run
make run-test-libc
```

Zobacz też: [[architektura]], [[testowanie]].

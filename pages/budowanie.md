# Budowanie

System budujemy na hoście z Linuksem dla architektury x86_64. Polecenia `make` na tej stronie dotyczą głównego katalogu Slopinuksa.

## Wymagania

Potrzebne są między innymi GCC, GNU binutils, GNU make, Python 3, cpio oraz Rust 1.96.0 z Clippy. Do [[uruchamianie|uruchomienia systemu]] potrzebujesz też QEMU i obrazu jądra.

```sh
make check-env
```

Jeśli kontrola zgłosi brak narzędzia, sprawdź jego wersję w `docs/DEPENDENCIES.md`.

## Kompilacja

```sh
make
```

Pliki wynikowe trafiają do `build/`. Audyt ELF sprawdza między innymi, czy programy systemowe nie wymagają dynamicznego konsolidatora ani bibliotek hosta.

## Pojedynczy komponent

Po zmianie w [[slopsh]] możesz przebudować samą powłokę i wykonać jej testy:

```sh
make slopsh
make slopsh-test
```

Więcej zestawów opisuje strona [[testowanie]].

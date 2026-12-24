# slopinit

slopinit działa jako PID 1. Uruchamia usługi w kolejności wynikającej z ich zależności i nadzoruje je do zamknięcia systemu.

## Stan usług

Po [[uruchamianie|uruchomieniu obrazu deweloperskiego]] wpisz w konsoli gościa:

```sh
slopctl list
slopctl status shell
```

Pierwsze polecenie wypisuje usługi, drugie pokazuje stan usługi odpowiedzialnej za [[slopsh|powłokę]].

## Dziennik

W obrazie z usługą `sloplogd` polecenie `sloplog -n 20` wyświetla ostatnie wpisy. Opcja `-u` ogranicza wynik do wskazanej usługi.

## Zamykanie systemu

Polecenie `slopctl poweroff` zleca PID 1 zatrzymanie usług i wyłączenie maszyny. Aby ponownie uruchomić system, użyj `slopctl reboot`.

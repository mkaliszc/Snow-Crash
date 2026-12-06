*** Level07 ***

```sh
level07@snowcrash:~$ cat README
You will never escape this
level07@snowcrash:~$ id  
uid=2007(level07) gid=2007(level07) groups=2007(level07)
level07@snowcrash:~$ ps
  PID TTY          TIME CMD
 2007 pts/0    00:00:00 jail.py
```

Bon on est en prison et il faut réussir a sortir je pense
comment trouver ce jail.py
et est-ce que c'est vrai ou juste des prints ???

```sh
level07@snowcrash:~$ 2+2
4
```

donc on est bien dans le python dans un bash ca ne fonctionne pas ca
On doit etre dans une sandbox donc commencer les truc de base 
les import os, trouver les path etc...

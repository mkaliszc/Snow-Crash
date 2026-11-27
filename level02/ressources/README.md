Arrivé sur le niveau 2

Le README donne ca :
```sh
level02@snowcrash:~$ cat README 
A Kourier never loses a package. Even after delivery.
```

Premiere hypothese peut etre tcpdump la vm ou analyser les packet

```sh
level02@snowcrash:~$ id
uid=1003(level02) gid=1005(level02) groups=1005(level02),1001(levelgroup)
level02@snowcrash:~$ whoami
level02
level02@snowcrash:~$ groups
level02 levelgroup
```

Recherche de perm :
```sh
level02@snowcrash:~$ find / -perm -2000 2>/dev/null
/run/log/journal
/usr/sbin/pam_extrausers_chkpwd
/usr/sbin/unix_chkpwd
/usr/local/share/fonts
/usr/bin/ssh-agent
/usr/bin/chage
/usr/bin/crontab
/usr/bin/expiry
/usr/lib/x86_64-linux-gnu/utempter/utempter
/var/crash
/var/local
/var/spool/cic
/var/log/journal
/var/log/journal/0a44df4a768c4b28a077d070d5477ec6
/var/lib/libuuid
/var/mail
```

Kourier trouver et rien de ne passe a l'exec :
```sh
level02@snowcrash:~$ find / -name kourier 2>/dev/null
/opt/snowcrash/level02/kourier
```

Recherche Processus :
```sh
level02@snowcrash:/opt/snowcrash/level02$ ps aux | grep "level02"
flag02       644  0.0  0.0   2692  1664 ?        Ss   19:16   0:00 /opt/snowcrash/level02/kourier
root        2215  0.0  0.2   9784  4972 pts/0    S    19:31   0:00 su level02
level02     2218  0.0  0.2   8788  5808 pts/0    S+   19:31   0:00 bash
level02     7428  0.0  0.5  20292 11376 ?        Ss   20:41   0:00 /usr/lib/systemd/systemd --user
level02     7429  0.0  0.1  21164  3584 ?        S    20:41   0:00 (sd-pam)
root        7518  0.0  0.5  14968 10548 ?        Ss   20:41   0:00 sshd: level02 [priv]
level02     7539  0.2  0.3  15128  7076 ?        S    20:42   0:01 sshd: level02@pts/1
level02     7540  0.0  0.2   8804  5736 pts/1    Ss   20:42   0:00 -bash
level02     8548  0.0  0.2  10892  4520 pts/1    R+   20:55   0:00 ps aux
level02     8549  0.0  0.1   6548  2272 pts/1    S+   20:55   0:00 grep --color=auto level02
```

En décompilant kourier on découvre que le code effectue ceci :

```c
local_470 = open("/tmp/kourier_delivery.tmp",0x241,0x1a4);
if ((int)local_470 < 0) {
  piVar2 = __errno_location();
  pcVar3 = strerror(*piVar2);
  syslog(3,"open %s: %s","/tmp/kourier_delivery.tmp",pcVar3);
  closelog();
}
else {
  local_450 = "qi0mauch9ahksha8b6dfe3p0kq\n";
  sVar4 = strlen("qi0mauch9ahksha8b6dfe3p0kq\n");
  local_448 = write(local_470,local_450,sVar4);
```

Le reste du code (tables de routage, manifests, métriques, `sign_package`...) n'est que du décor : des branches gardées par des conditions qui ne se déclenchent jamais (24h d'uptime à la ligne `0x15180 < ...`, `pid % 97 == 0`, le faux magic `0xbebafecaefbeadde` = `deadbeefcafebabe` lu à l'envers). Le seul comportement réel du binaire tient en 3 lignes : il ouvre `/tmp/kourier_delivery.tmp` et y écrit une chaîne codée en dur.

Détail des flags du `open` :
- `0x241` = `O_WRONLY | O_CREAT | O_TRUNC`
- `0x1a4` = `0644` en octal → le fichier est **lisible par tout le monde**

Donc `qi0mauch9ahksha8b6dfe3p0kq` n'est pas un secret caché : le programme le recrache dans un fichier monde-lisible.

**1ère méthode — décompilation** (le bloc ci-dessus) : on lit le littéral directement dans le code.

**2ème méthode — `strings`**, plus rapide, sans décompiler :
```sh
level02@snowcrash:/opt/snowcrash/level02$ strings kourier | grep -i ahksha
qi0mauch9ahksha8b6dfe3p0kq
```

**3ème méthode — le fichier dans `/tmp`**, la plus propre car elle exploite vraiment la faille. Le daemon `kourier` tourne en tant que **flag02** (vu dans le `ps aux` plus haut, PID 644) et a déjà écrit le fichier à son démarrage :
```sh
level02@snowcrash:~$ ls -l /tmp/kourier_delivery.tmp
-rw-r--r-- 1 flag02 flag02 27 Nov 27 19:16 /tmp/kourier_delivery.tmp
level02@snowcrash:~$ cat /tmp/kourier_delivery.tmp
qi0mauch9ahksha8b6dfe3p0kq
```

La vraie faille n'est donc pas "un mot de passe en dur dans le binaire", mais un **processus tournant en flag02 qui dépose un secret dans un chemin prévisible et monde-lisible** (`/tmp`, mode `0644`). Les méthodes 1 et 2 ne font que lire la chaîne dans le fichier du binaire ; seule la 3ème utilise le comportement réel du programme.

Le token récupéré est le mot de passe de level03 :
```
qi0mauch9ahksha8b6dfe3p0kq
```
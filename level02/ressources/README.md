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

flag02 trouver mais comment le lire ???
a analyser avec file / strings / objdump

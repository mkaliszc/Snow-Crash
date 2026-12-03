**Snow Crash — level06**

Arrivé sur le niveau 6

Le README / id / groups :
```sh
level06@snowcrash:~$ cat README 
Nothing passes through the Raven unread.
level06@snowcrash:~$ id
uid=1007(level06) gid=1009(level06) groups=1009(level06),1001(levelgroup),4006(raven)
level06@snowcrash:~$ groups
level06 levelgroup raven
```
J'appartiens au groupe raven

```sh
# ce que la recherche de group me donne
level06@snowcrash:~$ find / -group raven 2>/dev/null
/etc/raven
/etc/raven/raven.conf
/opt/snowcrash/level06/raven
/opt/snowcrash/level06/raven.pl
```

le fichier de conf donne ca :
```sh
level06@snowcrash:~$ cat /etc/raven/raven.conf 
# raven configuration
log_dir          = /var/log/snowcrash
max_size         = 10485760
retention_days   = 7
loglevel_pattern = ^(DEBUG|INFO|WARN|ERROR):
```

dans le dossier de chaque niveau 
```sh
level06@snowcrash:/opt/snowcrash/level06$ ls
raven  raven.pl
```
un binaire et un .pl
Raven donne ca :
```sh
level06@snowcrash:/opt/snowcrash/level06$ ./raven 
Raven log analyser v2.4.1
  Total lines   : 0
  Matched       : 0
  Skipped files : 2
  Errors        : 0
```

pour le .pl c'est du perl
# raven.pl - Snow Crash log analysis and compliance utility
# Performs structured validation and archival of application logs.
# Runs with elevated privileges to access restricted log directories.

investigation a faire dans le fichier

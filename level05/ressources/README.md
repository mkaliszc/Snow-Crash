Arrivé sur le niveau 5

Le README / id / group:
```sh
level05@snowcrash:~$ cat README 
The Metaverse runs on code. Code can be rewritten.
level05@snowcrash:~$ id
uid=1006(level05) gid=1008(level05) groups=1008(level05),986(metaverse),1001(levelgroup)
level05@snowcrash:~$ groups
level05 metaverse levelgroup
```
j'appartiens au group "metaverse" et "levelgroup" a retenir 


Dans le dossier du niveau, 2 fichiers :
```sh
level05@snowcrash:/opt/snowcrash/level05$ ls
metaverse.wasm  metaverse.wat
level05@snowcrash:/opt/snowcrash/level05$ ls -la
total 16
drwxrwxr-x  2 root metaverse 4096 Jun  9 19:03 .
drwxr-xr-x 18 root root      4096 Jun  9 19:04 ..
-rw-rw-r--  1 root metaverse  286 Jun  9 19:03 metaverse.wasm
-rw-r--r--  1 root root       855 Jun  9 19:03 metaverse.wat
```

Premiere chose, c'est quoi le .wasp et wat ???

le .wasp sert a lancer une web app a priori
"Wasp is a tool to build modern web applications"
https://wasp.sh/docs

et le .wat est :
"Security note

.wat is human-readable source text, but it can describe a module that, once converted to .wasm and executed, performs potentially unsafe or unexpected computations within the limits of the runtime environment"

donc peut etre une injection dans le .wat pour que le wasp redirige le flag vers la sortir standard ? 

Trouver encore un process timer :
```sh
level05@snowcrash:~$ systemctl list-timers -all | grep "meta*"
Tue 2026-12-01 19:40:53 UTC      20s Tue 2026-12-01 19:40:23 UTC    9s ago metaverse.timer                metaverse.service
```

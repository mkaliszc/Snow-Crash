Arrivé sur le niveau 3

Le README :
```sh
level03@snowcrash:~$ cat README
Every Burbclave has rules. Find the loophole.
```

Dans le dossier du niveau, un seul fichier, lisible mais pas modifiable :
```sh
level03@snowcrash:/opt/snowcrash/level03$ ls -l
total 4
-rw-r----- 1 flag03 level03 2327 Jun  9 19:03 CMakeLists.txt
```

Le `CMakeLists.txt` est rempli de décor (variables `BURBCLAVE_*`, build-type, checks plateforme...). Rien de tout ça n'est utilisé. La partie vivante, ce sont les dernières lignes :
```cmake
file(READ "/etc/burbclave/burbclave.conf" CONF_CONTENT)
string(REGEX MATCH "runtime_base=([^\n]+)" _ ${CONF_CONTENT})
set(RUNTIME_BASE ${CMAKE_MATCH_1})
string(REGEX MATCH "workspace=([^\n]+)" _ ${CONF_CONTENT})
set(WORKSPACE_NAME ${CMAKE_MATCH_1})
string(CONCAT RESOLVED_BUILD_PATH "${RUNTIME_BASE}" "/" "${WORKSPACE_NAME}")
include(${RESOLVED_BUILD_PATH}/build.cmake)
```

Point clé : en CMake, `include()` n'est pas un `#include` C, il **exécute** le fichier `.cmake` comme un script. Donc si je contrôle le `build.cmake` inclus, j'obtiens de l'exécution de code avec les droits de celui qui lance `cmake`.

Problème : `/etc/burbclave/` n'est pas lisible pour moi, et un `ps aux` ne montre rien.

Mais `ps` n'est qu'une photo instantanée : un job qui ne tourne que quelques secondes passe inaperçu. Le déclencheur est donc planifié. Je cherche côté timers systemd :
```sh
level03@snowcrash:~$ systemctl list-timers --all
# ...
Fri 2026-11-27 23:00:50 UTC  57s  Fri 2026-11-27 22:59:50 UTC  2s ago  burbclave.timer
```
Un timer qui se déclenche toutes les minutes. J'inspecte le service couplé :
```sh
level03@snowcrash:~$ systemctl cat burbclave.service
# /etc/systemd/system/burbclave.service
[Unit]
Description=Burbclave build runner (one-shot)
After=network.target

[Service]
Type=oneshot
User=flag03
ExecStart=/usr/bin/cmake -P /opt/snowcrash/level03/CMakeLists.txt
StandardOutput=null
StandardError=null
```

Tout se noue ici :
- `User=flag03` → le build tourne en flag03.
- `cmake -P` → mode script : le `CMakeLists.txt` est exécuté tel quel.
- `StandardOutput/Error=null` → je suis aveugle sur la sortie.

Il me reste à trouver le dossier d'injection (celui où `cmake` ira chercher `build.cmake`). J'énumère ce qui est inscriptible pour moi :
```sh
level03@snowcrash:~$ find / -writable -type d 2>/dev/null
# ...
/var/lib/burbclave
/var/lib/burbclave/staging
```

Ça reconstitue la conf que je ne peux pas lire :
```
runtime_base = /var/lib/burbclave
workspace    = staging
→ RESOLVED_BUILD_PATH = /var/lib/burbclave/staging
→ include(/var/lib/burbclave/staging/build.cmake)
```

La chaîne complète :
```
burbclave.timer (chaque minute)
  └─ burbclave.service  (User=flag03)
       └─ cmake -P /opt/snowcrash/level03/CMakeLists.txt
            └─ include(/var/lib/burbclave/staging/build.cmake)   ← exécuté en flag03
```

La faille : un service privilégié (flag03) exécute, via `cmake -P`, un fichier dont le chemin final tombe dans un dossier inscriptible par level03. En déposant mon propre `build.cmake` dans `/var/lib/burbclave/staging`, je fais exécuter du code arbitraire en flag03.



token level03 :
```sh
b209ea91ad7a5c2a0b0f4e195ca4
```

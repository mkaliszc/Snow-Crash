**Snow Crash — level05**

Arrivé sur le niveau 5

Le README / id / groups :
```sh
level05@snowcrash:~$ cat README 
The Metaverse runs on code. Code can be rewritten.
level05@snowcrash:~$ id
uid=1006(level05) gid=1008(level05) groups=1008(level05),986(metaverse),1001(levelgroup)
```
J'appartiens au groupe `metaverse`.

```sh
# ce que le groupe metaverse me donne
level05@snowcrash:~$ find / -group metaverse 2>/dev/null
/opt/snowcrash/level05
```

Dans le dossier du niveau, 2 fichiers :
```sh
level05@snowcrash:/opt/snowcrash/level05$ ls -la
total 16
drwxrwxr-x  2 root metaverse 4096 Jun  9 19:03 .
drwxr-xr-x 18 root root      4096 Jun  9 19:04 ..
-rw-rw-r--  1 root metaverse  286 Jun  9 19:03 metaverse.wasm
-rw-r--r--  1 root root       855 Jun  9 19:03 metaverse.wat
```

## Foothold

```sh
# le déclencheur planifié (même pattern que level03/04) — liste réduite à ce qui nous concerne
level05@snowcrash:/opt/snowcrash/level05$ systemctl list-timers
NEXT                          LEFT LAST                         PASSED UNIT             ACTIVATES
Wed 2026-12-02 18:55:25 UTC    22s Wed 2026-12-02 18:54:55 UTC   7s ago metaverse.timer  metaverse.service
# → metaverse.timer tire metaverse.service toutes les 30s


# le service
level05@snowcrash:/etc/systemd/system$ cat metaverse.service
[Service]
Type=oneshot
User=flag05
ExecStart=/usr/local/bin/wasmtime --dir=/ /opt/snowcrash/level05/metaverse.wasm
StandardOutput=journal
StandardError=journal
```

## .wasm / .wat — lever le contresens

Ce n'est **pas** Wasp (le framework web). C'est du **WebAssembly** :
- `.wasm` = le module compilé (binaire) → c'est **lui** que `wasmtime` exécute.
- `.wat` = le **même** module en format texte lisible (WebAssembly Text). Deux représentations d'un seul programme, pas deux outils.

Conséquence sur les permissions — et c'est ça la clé :
- `metaverse.wat` → `root:root 644` → **lecture seule** pour moi. C'est le décor : la « source » posée là pour comprendre le module, pas le point d'injection.
- `metaverse.wasm` → `root:metaverse rw` → **inscriptible par moi** (groupe `metaverse`). C'est l'artefact réellement exécuté, et je le contrôle.
- Le **dossier** lui-même est `drwxrwxr-x root metaverse` → group-writable : je pourrais aussi renommer le `.wasm` et déposer le mien. Deux chemins pour la même prise.

## La logique du foothold

Le README l'annonce : *« The Metaverse runs on code. Code can be rewritten. »* → l'angle n'est pas un template/config (level03/04) mais **l'exécutable lui-même**, réécrivable.

La chaîne complète :
```
metaverse.timer (chaque minute)
  └─ metaverse.service   (User=flag05, oneshot)
       └─ wasmtime --dir=/  metaverse.wasm   <- .wasm inscriptible via groupe metaverse
            └─ mon module  exécuté en flag05
                 └─ accès FS complet (--dir=/) avec les droits de flag05
                      └─ lit /home/flag05/.flag → écrit /tmp/.flag (monde-lisible)
```

Les deux maillons qui font la faille :
1. **Binaire group-writable.** Un service privilégié (flag05) exécute un fichier que level05 peut remplacer (ou renommer, le dossier étant lui aussi group-writable).
2. **`--dir=/`.** Par défaut un module WASM est sandboxé, aveugle au système de fichiers. Ce flag fait un *preopen* de `/` : le module hérite de l'accès FS de l'utilisateur qui le lance, donc **flag05**. Sans ce flag, remplacer le `.wasm` ne donnerait rien.

La faille : un service privilégié (flag05) exécute, via un runtime WASM lancé avec `--dir=/`, un module inscriptible par level05 (groupe `metaverse`). En remplaçant `metaverse.wasm` par mon propre module, j'obtiens de l'exécution de code en flag05 avec accès complet au FS.

## Fabrication du module

Plutôt que d'écrire du `.wat` à la main, je code en **C** et je compile vers WASI (la libc câble `open`/`read`/`write` sur les imports `wasi_snapshot_preview1`). Le module lit `/home/flag05/.flag` et recopie le contenu dans `/tmp/.flag`.

Compilation (toolchain WASI SDK / clang) :
```sh
clang --target=wasm32-wasip1 --sysroot=/usr/share/wasi-sysroot -O2 -o metaverse.wasm exploit.c
```
Puis déploiement via la session SSH existante (pas besoin d'ouvrir de port) :
```sh
ssh level05@snowcrash 'cat > /opt/snowcrash/level05/metaverse.wasm' < metaverse.wasm
```

## Exfiltration

La voie retenue : le module écrit le flag dans un **fichier monde-lisible**. `--dir=/` donne au module (en flag05) accès FS complet, donc il crée `/tmp/.flag`. Deux points à soigner :
- **Le mode est fixé dans le `open()` du module**, pas après coup : le fichier appartient à flag05, donc level05 ne peut pas le `chmod`. Il faut le créer directement en `0644` (bit « others read ») pour que level05 le relise.
- **Collision de propriétaire** : si un `/tmp/.flag` préexiste et appartient à un autre utilisateur, le `O_CREAT` de flag05 ne le réécrit pas et échoue en `EACCES`. Partir d'un fichier absent (ou d'un nom frais).

Après le tir du timer :
```sh
level05@snowcrash:~$ cat /tmp/.flag
viuaaale9huek52boumoomioc
```

token level05 :
```sh
viuaaale9huek52boumoomioc
```
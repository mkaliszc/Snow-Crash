**Snow Crash — level08**

Arrivé sur le niveau 8.

## Foothold

```sh
level08@snowcrash:~$ id
uid=1009(level08) gid=1011(level08) groups=1011(level08),1001(levelgroup),4007(blacksun)
```

J'appartiens au groupe `blacksun` (gid 4007). C'est le pivot d'accès.

Le vecteur n'est plus un fichier setuid ni un timer : c'est un **démon** qui tourne en permanence sous l'identité `flag08`.

```sh
level08@snowcrash:~$ ps aux | grep flag08
flag08  555  ... /opt/snowcrash/level08/blacksun
```

```sh
level08@snowcrash:~$ find / -user flag08 2>/dev/null
/run/blacksun
/run/blacksun/blacksun.sock      # socket UNIX, c'est l'interface
/home/flag08                     # le flag est dedans
/etc/blacksun                    # auth.key (illisible pour moi)
/opt/snowcrash/level08/blacksun  # le binaire
```

Droits sur le binaire : `-rwxr-x--- flag08 blacksun` → je ne peux que **l'exécuter** via le groupe (mais c'est flag08 qui l'a déjà lancé). Source `blacksun.c` lisible : `-rw-r----- root level08`.

## Modèle mental

Un serveur sur socket UNIX (`/run/blacksun/blacksun.sock`), protocole binaire, machine à états `INIT → AUTH → ADMIN`. Le socket est chmod 0660 et appartient au groupe `blacksun` → **mon appartenance au groupe `blacksun` me laisse m'y connecter**. Le démon tourne en flag08 → tout ce qu'il lit/écrit, il le fait avec les droits de flag08.

## Piste n°1 — la cible : `read_flag`

C'est la fonction qui tient le but. Elle ouvre `/home/flag08/.flag` et le renvoie. Elle n'est appelée qu'à **un seul endroit** : le handler de la commande `CMD_ADMIN`.

```c
static int read_flag(char * restrict out, size_t outsz)
{
    int fd = open(FLAG_PATH, O_RDONLY);          // FLAG_PATH = /home/flag08/.flag
    if (fd < 0) return -1;
    ssize_t n = read(fd, out, outsz - 1);
    close(fd);
    if (n <= 0) return -1;
    out[n] = '\0';
    char *nl = strchr(out, '\n'); if (nl) *nl = '\0';
    return 0;
}
```

→ Question directrice : **à quelle condition le démon exécute-t-il `CMD_ADMIN` pour moi ?** La réponse est dans la logique d'état (transitions + macro `CHECK_STATE`). C'est là qu'il faut creuser.

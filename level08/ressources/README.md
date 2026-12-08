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
/run/blacksun/blacksun.sock
/home/flag08
/etc/blacksun
/opt/snowcrash/level08/blacksun
```

Les droits :
```sh
drwxrwx---  flag08 blacksun   /run/blacksun/
srw-rw----  flag08 blacksun   blacksun.sock
-rwxr-x---  flag08 blacksun   blacksun
-r--r-----  root   level08    blacksun.c
-r--------  flag08 flag08     /etc/blacksun/auth.key
```

## Modèle mental

Un serveur sur socket UNIX (`/run/blacksun/blacksun.sock`), protocole binaire, machine à états `INIT → AUTH → ADMIN`. Le socket est chmod 0660 et appartient au groupe `blacksun` → **mon appartenance au groupe `blacksun` me laisse m'y connecter**. Le démon tourne en flag08 → tout ce qu'il lit/écrit, il le fait avec les droits de flag08.

Différence de fond avec 03→06 : il n'y a plus de tâche privilégiée à détourner par un fichier que j'écris. Le privilège vit dans un **processus persistant** ; je ne peux l'atteindre qu'en **lui parlant** par sa socket. L'appartenance au groupe me donne exactement ce droit — `connect()` — et rien d'autre.

## Remarque — la cible : `read_flag`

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

## Le vecteur - écrire un client

`nc`/`socat` ne suffisent pas facilement : le protocole est **binaire** (header de 8 octets + payload), pas du texte ligne à ligne. Il faut un petit programme (C ou Python) qui ouvre `AF_UNIX / SOCK_STREAM` vers la socket, sérialise le header, calcule le checksum attendu, et enchaîne les commandes dans le bon ordre d'états.

Le header, reconstitué depuis `msg_header_t` — une union de 8 octets :
```c
typedef union {
    uint8_t raw[8];
    struct {
        uint8_t  version : 3;
        uint8_t  state   : 2;
        uint8_t  cmd     : 3;
        uint32_t length;
        uint16_t checksum;
    } __attribute__((packed)) fields;
} msg_header_t;
```

Trois règles du protocole conditionnent le client :
- Payload : 4096 octets max.
- Le checksum n'est vérifié **que si `length > 0`**. Une commande sans payload n'a donc ni checksum à fournir ni clé à deviner.
- `ctx.state` est une variable **locale** à `handle_connection` (sur la pile) : elle ne survit pas à la fermeture de la connexion. Tout doit se jouer sur **une seule session maintenue ouverte**.

Les commandes :
| cmd | depuis | effet |
|---|---|---|
| `HELLO(0)` | `INIT` | payload ≥ 2 octets dont le magic `0xDEAD` → passe en `AUTH` |
| `AUTH(1)` | `AUTH` | payload 32 octets `memcmp` à `/etc/blacksun/auth.key` → passe en `ADMIN` |
| `ADMIN(2)` | — | si le garde d'état passe, lit le flag et le renvoie |
| `QUIT(3)` | — | ferme |

Le magic `0xDEAD` est **public** (il est dans la source) : franchir `INIT → AUTH` ne coûte rien. La vraie barrière, en apparence, c'est `AUTH → ADMIN`, qui exige la clé `auth.key` — illisible pour moi. C'est là que se noue : comment déclencher `CMD_ADMIN` sans franchir cette barrière ?

## La faille — un `>=` là où il fallait un `==`

Le contrôle d'état tient dans une macro :
```c
#define CHECK_STATE(ctx, required)                 \
    ( ((required) == STATE_ADMIN)                  \
        ? ((ctx)->state >= STATE_AUTH)             \
        : ((ctx)->state == (required)) )
```
Pour une commande ADMIN, le garde ne teste pas l'égalité à `STATE_ADMIN(2)` : il se **dégrade** en `ctx->state >= STATE_AUTH`, soit `>= 1`. Et le handler `CMD_ADMIN` ne vérifie **que** ce garde — entre lui et `read_flag`, il n'y a rien d'autre :

```c
else if (cmd == CMD_ADMIN) {
    if (UNLIKELY(!CHECK_STATE(&ctx, STATE_ADMIN)))     // l'unique garde
        continue;                                      // → "access denied"
    char flag[128] = {0};
    read_flag(flag, sizeof(flag));                     // ouvert et lu en flag08
    char resp[160];
    int  rlen = snprintf(resp, sizeof(resp), "ACCESS GRANTED\nFLAG=%s\n", flag);
    (void)write(cfd, resp, (size_t)rlen);
}
```

Or `STATE_AUTH(1)`, je l'atteins avec un simple `HELLO` — magic public, zéro authentification.

```
état requis « officiellement » par ADMIN :   STATE_ADMIN (2)
état réellement exigé par le garde :          >= STATE_AUTH (1)
état que HELLO me donne gratuitement :        STATE_AUTH (1)
                                              └──────► 1 >= 1  →  passe
```

**Cause racine** : une confusion sémantique entre « a fait le HELLO » (`STATE_AUTH`) et « s'est authentifié » (`STATE_ADMIN`). Le commentaire du code la trahit — *« ADMIN commands require the session to have passed the initial authentication handshake »* — alors que le handshake initial, c'est précisément le HELLO, pas l'AUTH.

## L'exploit

Sur une seule connexion tenue ouverte :
```
connect()
   │
   ├─ CMD_HELLO   magic 0xDEAD, checksum valide   →  "HELLO OK"   ctx.state : INIT → AUTH
   │
   └─ CMD_ADMIN   length = 0  (ni payload, ni checksum)
            └─ garde : ctx.state >= STATE_AUTH  →  passe
                 └─ read_flag() s'exécute en flag08
                      └─ "ACCESS GRANTED\nFLAG=..."
```
`CMD_AUTH`, la clé `auth.key` et le checksum ne sont jamais sollicités. Je passe à côté de la seule barrière réelle du protocole sans jamais la toucher.

## Fausses pistes écartées

- **Lecture directe de la clé** : `/etc/blacksun/auth.key` n'est pas lisible par level08.
- **Champ `state` du header** : jamais relu par le serveur. Pur leurre.

## Exfiltration

Contraste net avec 05/06 : là-bas l'exécution venait d'un timer invisible (détours par `/tmp` monde-lisible ou stdout de service). Ici je suis moi-même le client du dialogue : la réponse du démon me revient **directement sur la socket**. Aucune exfil à bricoler — le flag arrive dans le `read()` qui suit l'envoi d'ADMIN.

**La faille** : un démon privilégié (flag08) protège sa commande sensible par un garde d'état qui, pour ADMIN, teste `>= STATE_AUTH` au lieu de `== STATE_ADMIN`. Comme l'état `AUTH` s'obtient par un `HELLO` à magic public, j'atteins la commande qui lit le flag sans jamais fournir la clé d'authentification.

token level08 :
```sh
s5cAhoAfNT9GrgqykhZavyBg9
```
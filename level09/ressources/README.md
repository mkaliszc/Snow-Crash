**Snow Crash — level09**

Arrivé sur le niveau 9.

## Foothold

```sh
level09@snowcrash:~$ id
uid=1010(level09) gid=1012(level09) groups=1012(level09),1001(levelgroup),4008(da5id)
```

J'appartiens au groupe `da5id` (gid 4008). C'est le pivot : le README oriente vers un personnage nommé Da5id, et un groupe porte ce nom.

```sh
level09@snowcrash:~$ cat README
Da5id saw something he shouldn't have.
```

Je cherche donc ce qui m'est accessible via ce groupe :

```sh
level09@snowcrash:~$ find / -group da5id 2>/dev/null
/opt/snowcrash/level09/da5id
```

Un seul objet. Un binaire.

```sh
level09@snowcrash:/opt/snowcrash/level09$ ls -la
total 28
drwxr-xr-x  2 root   root   4096 Jun  9 19:04 .
drwxr-xr-x 18 root   root   4096 Jun  9 19:04 ..
-r-sr-x---  1 flag09 da5id 16896 Jun  9 19:03 da5id
```

Les droits, décortiqués :
```sh
-r-sr-x---   flag09   da5id   da5id
 │└┬┘└┬┘└┬┘
 │ │  │  └─ other : --- → fermé au monde
 │ │  └──── group : r-x → groupe da5id = moi → je LIS et j'EXÉCUTE le binaire
 │ └─────── owner : r-s → flag09 + bit SETUID (le s)
 └───────── fichier
```

**Tout se noue ici :** le bit **setuid** (`-r-s`) + propriétaire **flag09**. Quand je l'exécute, le processus tourne avec l'uid **flag09**, pas le mien. Et comme le groupe `da5id` a le droit de lecture (`r-x`), je peux aussi lire les octets du binaire — ce qui ouvrira une seconde voie plus loin. Le flag vit dans `/home/flag09/.flag`, illisible pour level09 ; c'est l'exécution setuid qui le lira à ma place.

Lancé sans argument, il attend un token :
```sh
level09@snowcrash:/opt/snowcrash/level09$ ./da5id
Usage: ./da5id <token>
```

## Méthode n°1 — décompiler le `main` et lire à travers le bruit

C'est la voie fidèle à la faille : comprendre ce que le binaire valide vraiment. Je le décompile (Ghidra). Le `main` fait ~200 lignes, et c'est délibéré : **l'essentiel du code est du décor** destiné à noyer la seule ligne qui compte.

Inventaire du bruit, à écarter un par un :

- **Appels système jetés.** En entrée, une bordée de `time()` / `getpid()` / `getuid()`, dont un `difftime()` calculé puis ignoré. Aucun résultat n'influence la suite — pur brouillage de l'analyse dynamique.
- **Un « fingerprint » maison.** Un hash sur le token, graine `0xdeadbeef`, constantes `0x9e3779b9` (nombre d'or) et `0xc2b2ae35` (finaliseur type MurmurHash). Impressionnant, et **jamais** utilisé dans la décision : il finit seulement dans un message d'audit (`fp=%08x`).
- **Une entropie de Shannon.** Calcul propre en base 2 sur la distribution des octets. Ne sert qu'à un seul test de « politique » (`entropie ≥ 1.5`), pas à dériver un secret.
- **Un XOR `0x5a`.** Le token est déchiffré octet par octet dans un buffer local… qui n'est **plus jamais relu**. Leurre intégral.
- **Un journal d'audit circulaire** (`s_audit_head`, `s_audit_count`, entrée `"pending"`) : alimenté à chaque passage, jamais relu non plus.

Une fois ce décor retiré, le binaire ne fait que deux choses :

1. **Une porte « politique de complexité »** (si `len > 3`) : le token doit contenir une lettre, une majuscule, une minuscule, ne pas commencer par un chiffre, avoir plus de 3 octets distincts, et une entropie `≥ 1.5`.
2. **Une porte « mot de passe »** : comparaison octet par octet avec une chaîne **codée en dur**, sur exactement 12 caractères, puis lecture du flag.

Le cœur, débarrassé du reste :
```c
for (i = 0; i < 12; i++) {
    printf("checking byte %zu...\n", i);
    if (buf[i] != "Iheartpwnage"[i])     // ← la seule ligne qui décide
        goto rejected;
}
if (buf[12] == '\0') {
    FILE *f = fopen("/home/flag09/.flag", "r");   // ouvert en flag09 (setuid)
    ...
    printf("TOKEN ACCEPTED.\nFlag: %s\n", flag);
}
```

Le secret est donc `Iheartpwnage`, en clair dans le `.rodata`. Subtilité à vérifier : cette même chaîne doit aussi franchir la porte politique. Je le contrôle à la main — `I` (majuscule), `heartpwnage` (minuscules), 10 octets distincts sur 12 (`a` et `e` reviennent une fois), entropie ≈ 3,25 bits. Les deux portes passent d'un coup. Pas de contradiction à résoudre : le concepteur a choisi un secret qui satisfait sa propre politique.

## Méthode n°2 — `strings`, le raccourci

Puisque le groupe `da5id` me laisse **lire** le binaire, et que le secret est une chaîne en dur, je n'ai en réalité pas besoin de décompiler :

```sh
level09@snowcrash:/opt/snowcrash/level09$ strings da5id | grep hear   # grep pour nettoyer l'output
Iheartpwnage
```

Deux secondes. La décompilation sert à *comprendre* la faille ; `strings` l'*exploite*.

## Exploitation

```sh
level09@snowcrash:/opt/snowcrash/level09$ ./da5id Iheartpwnage
checking byte 0...
checking byte 1...
checking byte 2...
checking byte 3...
checking byte 4...
checking byte 5...
checking byte 6...
checking byte 7...
checking byte 8...
checking byte 9...
checking byte 10...
checking byte 11...
TOKEN ACCEPTED.
Flag: s19q3m3u4toaequegh8ahpicel
```

La chaîne complète :
```
./da5id  (-r-sr-x---  owner flag09 + SETUID)
   └─ je l'exécute via le groupe da5id   ← le process bascule en uid flag09
        └─ strcmp(token, "Iheartpwnage")  ← secret en dur dans .rodata
             └─ fopen("/home/flag09/.flag")  ← lu AVEC les droits de flag09
                  └─ flag renvoyé sur stdout   ← exfiltration directe
```

## Fausses pistes et observations

- **Tout le `main` sauf 3 lignes.** Hash, entropie, XOR, audit, appels système : conçus pour faire croire à une vérification cryptographique sérieuse. La leçon de reverse du niveau, c'est justement d'isoler le vrai chemin de décision du décor.
- **Oracle de progression.** Le binaire imprime `checking byte N...` et s'arrête au premier octet faux (`rejected at byte %u`). Il **fuit donc où ma saisie cesse d'être correcte**. Sans jamais lire le code ni faire `strings`, cet oracle transforme une force brute de l'ordre de `95^12` en une recherche octet par octet (~`95 × 12`). C'est la même famille que les timing attacks sur comparaison de mots de passe / padding oracles : la vraie faiblesse n'est pas seulement « secret en dur », c'est aussi « l'erreur raconte la progression ».

La faille : un binaire **setuid flag09**, exécutable **et lisible** par le groupe `da5id` auquel appartient level09, qui protège l'accès au flag par un secret codé en dur — récupérable par simple lecture du binaire (`strings`), et de surcroît comparé avec une fuite de progression octet par octet.

token level09 :
```sh
s19q3m3u4toaequegh8ahpicel
```
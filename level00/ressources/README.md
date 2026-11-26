**Snow Crash**


En arrivant sur le niveau 0, il y'a juste un README qui contient :
```sh
level00@snowcrash:~$ cat README 
Hiro Protagonist. Last of the freelance hackers. Or so he thinks.
```

Executable "hiro" trouver dans le dossier "/opt/snowcrash/level00" avec :
```sh
find / -perm -4000
```

On peut trouver l'éxecutable hiro avec un grep ou find :
```sh
level00@snowcrash: find / -name "hiro"
/opt/snowcrash/level00/hiro
```

Execution possible de "hiro" avec l'utilisateur "level00"
```sh
level00@snowcrash:/opt/snowcrash/level00$ ls -la
total 36
drwxr-xr-x  2 root   root     4096 Jun  9 19:03 .
drwxr-xr-x 18 root   root     4096 Jun  9 19:04 ..
-r-sr-x---  1 flag00 level00 27112 Jun  9 19:03 hiro
```

```sh
level00@snowcrash:/opt/snowcrash/level00$ ./hiro 
[*] Checking credentials...
[*] Access granted — welcome, flag00
flag00@snowcrash:~$ pwd
/home/flag00
```

Un fois éxécuté ca nous déplace dans "/home/flag00/"
```sh
flag00@snowcrash:~$ pwd
/home/flag00
flag00@snowcrash:~$ ls -l
total 12
drwxr-x--- 2 flag00 flag00 4096 Jan  1 00:00 .
drwxr-xr-x 22 root   root   4096 Jan  1 00:00 ..
-r-------- 1 flag00 flag00   32 Jan  1 00:00 .flag
-rwsr-x--- 1 flag00 level00  12288 Jan  1 00:00 hiro
```
Mais rien ne fonctionne une fois dans le bash on ne peux plus rien faire du tout
donc c'était un honeypot

j'ai donc fait un strings de hiro et filtrer sur les flags je suis tomber sur :
```sh
level00@snowcrash:/opt/snowcrash/level00$ strings hiro | grep "flag"
flag00
flag00@snowcrash:~$ 
 welcome, flag00
uid=3000(flag00) gid=3000(flag00) groups=3000(flag00)
flag00
/home/flag00
HOME=/home/flag00
USER=flag00
LOGNAME=flag00
drwxr-x--- 2 flag00 flag00 4096 Jan  1 00:00 .
-r-------- 1 flag00 flag00   32 Jan  1 00:00 .flag
-rwsr-x--- 1 flag00 level00  12288 Jan  1 00:00 hiro
flag_data
g_shutdown_flag
.flag_data
```


et le .flag_data est la chose la plus surprenante donc j'ai 
objdump hiro
```sh
0000000000004640 <flag_data>:
    4640:66 32 61 76          data16 xor 0x76(%rcx),%ah
    4644:35 69 6c 30 32       xor    ,%eax
    4649:70 75                jo     46c0 <__GNU_EH_FRAME_HDR+0x64>
    464b:61                   (bad)
    464c:6e                   outsb  %ds:(%rsi),(%dx)
    464d:6f                   outsl  %ds:(%rsi),(%dx)
    464e:37                   (bad)
    464f:6e                   outsb  %ds:(%rsi),(%dx)
    4650:61                   (bad)
    4651:61                   (bad)
    4652:66 36 61             data16 ss (bad)
    4655:64 61                fs (bad)
    4657:66 33 61 00          xor    0x0(%rcx),%sp
```

```txt
hex to text :
66 32 61 76 35 69 6c 30 32 70 75 61 6e 6f 37 6e 61 61 66 36 61 64 61 66 33 61 00

Donne :
f2av5il02puano7naaf6adaf3a
```

qui est donc le mdp pour passer au lvl01

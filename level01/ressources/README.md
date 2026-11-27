
Arrivé sur le niveau 1 
```sh
level01@snowcrash:~$ cat README 
Gargoyles never stop collecting.
level01@snowcrash:~$ whoami
level01
level01@snowcrash:~$ id
uid=1002(level01) gid=1004(level01) groups=1004(level01),1001(levelgroup)
```

seul truc bizarre trouvé le dossier journal de log : 
```sh
level01@snowcrash:~$ find / -perm -2000 2>/dev/null                        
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

En analysant le journal avec journalctl je suis tombé sur ca :
```sh
Nov 26 15:15:57 snowcrash systemd[13801]: launchpadlib-cache-clean.service - Clean up old files in the Launchpadlib cache was skipped because of an unmet condition check (ConditionPathExist
s=/home/level01/.launchpadlib/api.launchpad.net/cache).
-- Boot 2a9c40d97498456480c13bc3a0ef7e2b --

Nov 26 20:34:39 snowcrash su[6129]: FAILED SU (to flag01) level01 on pts/0
-- Boot b3ee3026d68448e8b647b09be7d9c1e6 --

```


et en filtrant sur les su
```sh
level01@snowcrash:/var/log/journal$ journalctl -D /var/log/journal/0a44df4a768c4b28a077d070d5477ec6 --no-pager | less | grep "su"
Hint: You are currently not seeing messages from other users and the system.
      Users in groups 'adm', 'systemd-journal' can see all messages.
      Pass -q to turn off this notice.
Nov 26 20:34:38 snowcrash su[6129]: pam_unix(su:auth): authentication failure; logname=level01 uid=1002 euid=0 tty=/dev/pts/0 ruser=level01 rhost=  user=flag01
Nov 26 20:34:39 snowcrash su[6129]: FAILED SU (to flag01) level01 on pts/0
Nov 27 09:25:05 snowcrash su[52620]: pam_unix(su:auth): authentication failure; logname=level01 uid=1002 euid=0 tty=/dev/pts/0 ruser=level01 rhost=  user=flag01
Nov 27 09:25:07 snowcrash su[52620]: FAILED SU (to flag01) level01 on pts/0
Nov 27 09:25:22 snowcrash su[52650]: pam_unix(su:auth): authentication failure; logname=level01 uid=1002 euid=0 tty=/dev/pts/0 ruser=level01 rhost=  user=flag01
Nov 27 09:25:24 snowcrash su[52650]: FAILED SU (to flag01) level01 on pts/0
Nov 27 09:26:01 snowcrash su[52692]: pam_unix(su:auth): authentication failure; logname=level01 uid=1002 euid=0 tty=/dev/pts/0 ruser=level01 rhost=  user=flag01
Nov 27 09:26:03 snowcrash su[52692]: FAILED SU (to flag01) level01 on pts/0
Nov 27 09:26:56 snowcrash su[52770]: pam_unix(su:auth): authentication failure; logname=level01 uid=1002 euid=0 tty=/dev/pts/0 ruser=level01 rhost=  user=level02
Nov 27 09:26:58 snowcrash su[52770]: FAILED SU (to level02) level01 on pts/0
Nov 27 09:27:07 snowcrash su[52776]: pam_unix(su:auth): authentication failure; logname=level01 uid=1002 euid=0 tty=/dev/pts/0 ruser=level01 rhost=  user=level02
Nov 27 09:27:09 snowcrash su[52776]: FAILED SU (to level02) level01 on pts/0
```


En observant les processus je suis tombé :
```sh
level01@snowcrash:/home/level01$ ps aux | grep -i "gargoyle"
flag01       669  0.0  0.0   2688  1212 ?        S    19:08   0:00 /opt/snowcrash/level01/gargoyle kooda7puivaav1idi4f57q8iq0
```


MDP pour le level02 :
kooda7puivaav1idi4f57q8iq0

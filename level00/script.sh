#!/bin/bash

echo " ------ Connection au serveur ------ "
sshpass -p "level00" ssh level00@127.0.0.1 -p 4242 <<EOF

cd /opt/snowcrash/level00
echo " ----------- Emplacement du binaire ----------- "
pwd
ls

echo " ----------- Dump du binaire ----------- "
objdump -h hiro | grep flag_data
objdump -s -j .flag_data hiro

EOF

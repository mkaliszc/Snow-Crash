#!/bin/bash

echo " ------ Connection au serveur ------ "
sshpass -p "f2av5il02puano7naaf6adaf3a" ssh level01@127.0.0.1 -p 4242 <<EOF

echo "Readme : "
cat README
echo ""

echo " ------ Gargoyle processus ------ "

ps aux | grep -i "gargoyle"

EOF

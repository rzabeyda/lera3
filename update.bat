@echo off
cd /d C:\lera3
python build.py
ssh root@84.200.33.70 "mkdir -p /root/lera3-upload /var/www/antireope"
scp -r site/. root@84.200.33.70:/var/www/antireope/
scp server.py nginx-antireope.conf lera3.service setup-server.sh root@84.200.33.70:/root/lera3-upload/
ssh root@84.200.33.70 "chmod -R a+rX /var/www/antireope"
echo GOTOVO - obnovi stranicu (Ctrl+F5)
pause

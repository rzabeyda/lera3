#!/bin/bash
# One-time server setup: adds a new nginx site and a new service; other sites are untouched.
set -e
mkdir -p /var/www/antireope /opt/lera3
cp /root/lera3-upload/server.py /opt/lera3/
cp /root/lera3-upload/nginx-antireope.conf /etc/nginx/sites-available/antireope
ln -sf /etc/nginx/sites-available/antireope /etc/nginx/sites-enabled/antireope
cp /root/lera3-upload/lera3.service /etc/systemd/system/lera3.service
chmod -R a+rX /var/www/antireope
systemctl daemon-reload
systemctl enable --now lera3
nginx -t && systemctl reload nginx
echo OK

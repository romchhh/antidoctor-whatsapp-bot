#!/bin/bash
source /root/antidoctor-whatsapp-bot/myenv/bin/activate
nohup python3 /root/antidoctor-whatsapp-bot/main.py > /dev/null 2>&1 &

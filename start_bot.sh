#!/bin/bash
source /root/WhatsappBot/myenv/bin/activate
nohup python3 /root/WhatsappBot/main.py > /dev/null 2>&1 &

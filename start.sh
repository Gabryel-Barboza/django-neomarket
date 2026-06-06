#!/bin/bash

# Executa migrations na inicializacao (banco via Docker)
python manage.py migrate
# Sobe o servidor de dev em todas as interfaces (porta 8080)
python manage.py runserver 0.0.0.0:8080
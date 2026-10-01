#!/bin/sh

set -e

case "$APP_MODE" in
    web)
        exec python manage.py runserver 0.0.0.0:8000
        ;;
    worker)
        exec python manage.py rqworker default
        ;;
    *)
        echo "APP_MODE inválido: $APP_MODE"
        echo "Use: web ou worker"
        exit 1
        ;;
esac
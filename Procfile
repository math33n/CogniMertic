release: python manage.py migrate --noinput && python manage.py seed_questions
web: gunicorn iq_platform.wsgi:application --bind 0.0.0.0:$PORT --workers 2

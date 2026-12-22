# Amanpulo — лабораторная работа №7

Сервис бронирования столиков ресторана Beach Club.

## Запуск

1. Скопируйте .env.example в .env и задайте собственные пароль и секретный ключ.
2. Выполните docker compose up --build.
3. Создайте администратора: docker compose exec web python manage.py createsuperuser.
4. Откройте http://localhost:8000/ и http://localhost:8000/admin/.

## Проверка

docker compose exec web python manage.py test

Гость может просматривать и искать столики. Зарегистрированный пользователь может бронировать и отменять собственные бронирования. Администратор управляет данными и выгружает XLSX с выбранными полями.

PostgreSQL содержит связанные модели Restaurant, Table и Booking. Пароли хешируются Django, запросы выполняются через ORM, шаблоны экранируют HTML, POST-формы защищены CSRF.

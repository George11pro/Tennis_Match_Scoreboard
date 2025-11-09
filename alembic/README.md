Проект “Табло теннисного матча”
Веб-приложение, реализующее табло счёта теннисного матча.

Тз проекта

Приложение доступно по адресу: http://185.221.155.82:8080/

Функционал приложения
Приложение позволяет создавать, просматривать и редактировать теннисные матчи. Реализованы следующие функции:

Создание нового матча
Просмотр законченных матчей, поиск матчей по именам игроков
Подсчёт очков в текущем матче
Установка и запуск
Склонируйте репозиторий:

git clone https://github.com/EgorFurman/TennisMatchScoreboard.git
Установите MySQL:

Инструкции по установке MySQL
Создайте пользователя для базы данных.
Создайте базу данных tennis_scoreboard:
sql CREATE DATABASE tennis_scoreboard; 	
Создайте виртуальное окружение:

На Windows
python -m venv venv
На MacOS/Linux
python3.10 -m venv venv
Установите зависимости:

pip install -r requirements.txt
Сконфигурируйте .env в соответствие с примером:

DB_DRIVER = mysql+pymysql
DB_USER = your_username  # Ваше имя пользователя MySQL
DB_PASSWORD = your_password  # Ваш пароль MySQL
DB_HOST = localhost
DB_PORT = 3306
DB_NAME = tennis_scoreboard # Имя вашей базы данных
Обновите базу данных до последней версии:

alembic upgrade head
Запустите проект:

На Windows
python main.py
На MacOS/Linux
python3.10 main.py
Стек
Python 3.10 или выше
waitress
MySQL
SQLAlchemy
Jinja2
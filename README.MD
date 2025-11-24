Проект “Табло теннисного матча”

Проект "Табло теннисного матча" представляет собой веб-приложение, 
которое позволяет отслеживать и управлять текущими и завершенными теннисными матчами. 
Приложение предоставляет возможность создавать новые матчи, просматривать статистику завершенных матчей, 
а также отслеживать текущий счет в реальном времени.

Тз проекта
[техническое задание проекта](https://zhukovsd.github.io/python-backend-learning-course/projects/tennis-scoreboard/)

Приложение доступно по адресу: http://localhost:8080

Установка и запуск
Склонируйте репозиторий:

Git clone https://github.com/George11pro/Tennis_Match_Scoreboard.git
cd Tennis_Match_Scoreboard

Установите MySQL:

Создайте пользователя для базы данных.
Создайте базу данных tennis_scoreboard:
sql CREATE DATABASE tennis_scoreboard; 	

Создайте виртуальное окружение:
На Windows
python -m venv venv
На MacOS/Linux
python3.13 -m venv venv

Установите зависимости:
pip install -r requirements.txt
Сконфигурируйте .env в соответствии с примером:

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
python3.13 main.py

Стек
Python 3.13 или выше
MySQL
SQLAlchemy
Jinja2
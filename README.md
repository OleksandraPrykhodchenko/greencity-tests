# GreenCity Events Page Automated Tests

Цей проєкт містить автоматизовані тести для сторінки "Події" (Events) веб-сайту GreenCity.
Тести написані на Python з використанням Selenium WebDriver та стандартного модуля `unittest`.
У проєкті не використовуються сторонні фреймворки (такі як pytest) та патерн Page Object, згідно з технічним завданням.

## 🔗 Посилання на сторінку тестування

[GreenCity Events Page](https://www.greencity.cx.ua/#/greenCity/events)

## ⚙️ Вимоги до оточення

1. Встановлений Python (версії 3.8 або вище).

2. Браузер Google Chrome.

3. ChromeDriver (зазвичай Selenium Manager в останніх версіях завантажує його автоматично).

## 🚀 Інструкція запуску тестів

1. **Клонуйте репозиторій або завантажте файли.**

2. **Перейдіть у папку проєкту:**

   ```bash
   cd greencity-tests
   ```

3. **Створіть віртуальне середовище (рекомендовано):**

   ```bash
   python -m venv venv
   source venv/bin/activate  # Для Linux/Mac
   # або
   venv\Scripts\activate  # Для Windows
   ```

4. **Встановіть залежності:**

   ```bash
   pip install -r requirements.txt
   ```

5. **Налаштуйте тестові дані (ВАЖЛИВО!):**
   Відкрийте файл `tests/test_events_page.py` та змініть значення змінних `TEST_EMAIL` та `TEST_PASSWORD` на ваші реальні облікові дані для авторизації на GreenCity, інакше тест створення події (TC-03) не пройде.

6. **Запустіть тести:**

   ```bash
   python -m unittest discover tests
   ```

## 👤 Автор

Приходченко Олександра
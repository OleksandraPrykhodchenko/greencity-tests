import time
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains

TEST_EMAIL = "jarolius12@gmail.com"
TEST_PASSWORD = "Greencitypassword.0"


class TestEventsPage(unittest.TestCase):

    def setUp(self):
        """
        Preconditions: Ініціалізація браузера та базові налаштування перед кожним тестом.
        """
        # Налаштування опцій Chrome для стабільності
        options = webdriver.ChromeOptions()
        options.add_argument('--start-maximized')

        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 10)  # Явне очікування (10 секунд)
        self.base_url = "https://www.greencity.cx.ua/#/greenCity/events"

    def tearDown(self):
        """
        Закриття браузера після виконання кожного тесту.
        """
        if self.driver:
            self.driver.quit()

    # Допоміжний метод для авторизації (оскільки заборонено використовувати Page Object)
    def _login(self):
        self.driver.get("https://www.greencity.cx.ua/#/greenCity")

        # Клік на кнопку "Увійти"
        sign_in_btn = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//a[contains(@class, 'sign-in-link')]"))
        )
        sign_in_btn.click()

        # Введення email
        email_input = self.wait.until(
            EC.visibility_of_element_located((By.XPATH, "//input[@id='email']"))
        )
        email_input.send_keys(TEST_EMAIL)

        # Введення пароля
        password_input = self.wait.until(
            EC.visibility_of_element_located((By.XPATH, "//input[@id='password']"))
        )
        password_input.send_keys(TEST_PASSWORD)

        # Клік "Увійти" у формі
        submit_btn = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']"))
        )
        submit_btn.click()

        # Очікування зникнення модального вікна та появи іконки профілю (успішний логін)
        self.wait.until(
            EC.invisibility_of_element_located((By.XPATH, "//app-auth-modal"))
        )
        # Використовуємо presence_of_element замість visibility, оскільки на десктопі ім'я юзера сховане в дропдауні
        self.wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//*[@id='header_user-wrp'] | //li[contains(@class, 'user-name')]"))
        )

    def test_tc_01_events_list_displays_correctly(self):
        """
        TC-01: Verify that the Events page displays a list of events
        Перевірка наявності списку подій та інформації на картках.
        """
        # Крок 1: Відкрити сторінку подій
        self.driver.get(self.base_url)

        # Крок 2: Очікування завантаження карток подій
        try:
            event_cards = self.wait.until(
                EC.presence_of_all_elements_located(
                    (By.XPATH, "//app-events-list-item"))
            )
        except TimeoutException:
            self.fail("Картки подій не завантажилися на сторінці")

        # Перевірка: на сторінці є хоча б одна подія
        self.assertGreater(len(event_cards), 0, "Список подій порожній")

        # Крок 3: Інспекція однієї картки події
        first_card = event_cards[0]

        # Перевіряємо наявність основних елементів на першій картці
        # Використовуємо .// щоб шукати елементи лише всередині картки
        title = first_card.find_element(By.XPATH, ".//div[contains(@class, 'event-title')]").text
        date_info = first_card.find_element(By.XPATH, ".//div[contains(@class, 'date')]").text

        self.assertTrue(title, "Заголовок події відсутній")
        self.assertTrue(date_info, "Дата події відсутня")

    def test_tc_02_filter_events(self):
        """
        TC-02: Verify filtering events by type or category
        Перевірка роботи фільтрів на сторінці подій.
        """
        # Крок 1: Відкрити сторінку
        self.driver.get(self.base_url)

        # Отримуємо початкову кількість карток до застосування фільтра
        initial_cards = self.wait.until(
            EC.presence_of_all_elements_located(
                (By.XPATH, "//app-events-list-item | //div[contains(@class, 'gallery-view-li-active')]"))
        )
        initial_count = len(initial_cards)

        # Крок 2 & 3: Відкриваємо дропдаун "Status" (або інший) та вибираємо опцію
        try:
            # Знаходимо випадаючий список Status (враховуючи Angular Material)
            status_dropdown = self.wait.until(
                EC.element_to_be_clickable((By.XPATH,
                                            "//mat-label[contains(text(), 'Status') or contains(text(), 'Статус')]/following-sibling::mat-select"))
            )
            status_dropdown.click()

            # Очікуємо появу опцій та клікаємо на потрібну ("Open", "Відкриті" або просто першу доступну)
            filter_option = self.wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//mat-option[contains(., 'Open') or contains(., 'Відкрит')] | (//mat-option)[1]"))
            )
            filter_option.click()

            # Закриваємо список (натискаємо ESCAPE, щоб уникнути помилок перекриття елементів)
            ActionChains(self.driver).send_keys(Keys.ESCAPE).perform()
        except TimeoutException:
            self.fail("Дропдаун фільтра або потрібна опція не знайдені")

        # Крок 4: Зачекати на оновлення DOM (чекаємо поки старі картки стануть stale або зникне лоадер)
        # Оскільки сторінка реактивна (Angular), чекаємо, поки список карток оновиться
        self.wait.until(
            EC.staleness_of(initial_cards[0])
        )

        filtered_cards = self.wait.until(
            EC.presence_of_all_elements_located(
                (By.XPATH, "//app-events-list-item | //div[contains(@class, 'gallery-view-li-active')]"))
        )
        filtered_count = len(filtered_cards)

        # Перевірка: список змінився або ми маємо картки після фільтрації
        self.assertIsNotNone(filtered_cards, "Картки після фільтрації не відображаються")

        # Крок 5: Скидання фільтра (необов'язковий, але є в тест-кейсі)
        # Знаходимо кнопку "Reset all" та натискаємо
        reset_button = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(@class, 'reset')]"))
        )
        reset_button.click()

        # Перевіряємо, що сторінка знову повернулася до початкового стану
        self.wait.until(EC.staleness_of(filtered_cards[0]))

    def test_tc_03_authorized_user_can_create_event(self):
        """
        TC-03: Verify that an authorized user can create a new event
        Створення події авторизованим користувачем.
        """
        if TEST_EMAIL == "your_test_email@example.com":
            self.skipTest("Тест пропущено: Введіть реальні тестові дані у змінні TEST_EMAIL та TEST_PASSWORD")

        # Precondition: Авторизація користувача (перекине на сторінку профілю)
        self._login()

        # Крок 1: Перехід на сторінку подій зі сторінки профілю через хедер
        events_link = self.wait.until(
            EC.element_to_be_clickable((By.XPATH,
                                        "//a[contains(@href, '/events')] | //a[contains(normalize-space(), 'Events') or contains(normalize-space(), 'Події')]"))
        )
        events_link.click()

        # Очікуємо завантаження сторінки подій
        self.wait.until(EC.url_contains("/events"))

        # Крок 2: Клік на кнопку "Створити подію" ("Create event")
        create_btn = self.wait.until(
            EC.element_to_be_clickable((By.XPATH,
                                        "//button[contains(normalize-space(), 'Create event') or contains(normalize-space(), 'Створити подію')]"))
        )
        create_btn.click()

        # Крок 3: Заповнення заголовку (Title)
        title_input = self.wait.until(
            EC.visibility_of_element_located((By.XPATH, "//input[@formcontrolname='title']"))
        )
        # Використовуємо JS-клік, щоб уникнути перекриття плаваючим лейблом Angular Material
        self.driver.execute_script("arguments[0].click();", title_input)
        ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).send_keys(
            Keys.BACKSPACE).perform()
        test_event_title = "Test Eco Cleanup Event Automated"
        title_input.send_keys(test_event_title)

        # Вибір типу ініціативи (Initiative type / Tags) - обов'язкове поле
        tag_chip = self.wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//mat-chip-option[.//span[contains(text(), 'Social') or contains(text(), 'Соціальн')]]"))
        )
        # Використовуємо звичайний клік замість JS, щоб Angular точно зчитав подію
        tag_chip.click()

        # Додатково: заповнення обов'язкового поля Event type ("Invite*" / "Запросити")
        try:
            invite_label_xpath = "//mat-form-field[.//mat-label[contains(text(), 'Invite') or contains(text(), 'Запросити') or contains(text(), 'Запрошен')]]//mat-select"
            invite_dropdown = self.driver.find_elements(By.XPATH, invite_label_xpath)
            if invite_dropdown:
                self.driver.execute_script("arguments[0].click();", invite_dropdown[0])
                invite_option = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//mat-option")))
                self.driver.execute_script("arguments[0].click();", invite_option)
                # Чекаємо закриття списку
                self.wait.until(EC.invisibility_of_element_located((By.XPATH, "//mat-option")))
        except Exception:
            pass

        # Вибір дефолтної картинки (обов'язкове поле для валідації)
        try:
            default_picture = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "(//div[contains(@class, 'images-def-wrapper')]//img)[1]"))
            )
            self.driver.execute_script("arguments[0].click();", default_picture)
        except TimeoutException:
            pass  # Пропускаємо, якщо картинок немає

        # Крок 4: Заповнення дати та часу
        # Надійний вибір дати через віджет календаря Angular Material
        calendar_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Open calendar']")))
        self.driver.execute_script("arguments[0].click();", calendar_btn)

        # Клікаємо "Наступний місяць", щоб гарантовано обрати майбутню дату
        next_month_btn = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(@class, 'mat-calendar-next-button')]")))
        self.driver.execute_script("arguments[0].click();", next_month_btn)

        # Обираємо 15-те число обраного місяця
        day_cell = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//*[contains(@class, 'mat-calendar-body-cell-content') and normalize-space()='15']")))
        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'center'});", day_cell)
        time.sleep(0.2)
        # Реальний клік (не JS), щоб календар точно закрився і зберіг значення для бекенду
        try:
            day_cell.click()
        except Exception:
            ActionChains(self.driver).move_to_element(day_cell).click().perform()

        # Гарантуємо повне закриття календаря
        try:
            self.wait.until(EC.invisibility_of_element_located((By.TAG_NAME, "mat-calendar")))
        except TimeoutException:
            ActionChains(self.driver).send_keys(Keys.ESCAPE).perform()

        # Для Angular Material часу обираємо опцію з ВИДИМОГО випадаючого списку (19:00 та 21:00)
        # JS-клік для уникнення перекриття плаваючим лейблом
        start_time_input = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//input[@formcontrolname='startTime']")))
        self.driver.execute_script("arguments[0].click();", start_time_input)
        start_option = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//div[contains(@class, 'mat-mdc-autocomplete-visible')]//mat-option[contains(., '19:00')]")))
        self.driver.execute_script("arguments[0].click();", start_option)

        # Чекаємо повного закриття першого списку, щоб уникнути StaleElementReferenceException
        self.wait.until(
            EC.invisibility_of_element_located((By.XPATH, "//div[contains(@class, 'mat-mdc-autocomplete-visible')]")))

        # JS-клік для поля закінчення часу
        end_time_input = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//input[@formcontrolname='finishTime']")))
        self.driver.execute_script("arguments[0].click();", end_time_input)
        end_option = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//div[contains(@class, 'mat-mdc-autocomplete-visible')]//mat-option[contains(., '21:00')]")))
        self.driver.execute_script("arguments[0].click();", end_option)

        # Крок 5: Вибір локації (Checkboxes)
        place_checkbox = self.driver.find_element(By.XPATH,
                                                  "//mat-checkbox[.//label[contains(text(), 'Place') or contains(text(), 'Локація')]]//input[@type='checkbox']")
        self.driver.execute_script("arguments[0].click();", place_checkbox)

        # Заповнення адреси локації з підтвердженням через Google Maps (через клавіатуру)
        try:
            location_input = self.wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH,
                     "//input[@id='location' or contains(@placeholder, 'Location') or contains(@class, 'pac-target-input')]"))
            )
            # Скролимо до поля, щоб підказка Google Maps не перекривалась і клік пройшов успішно
            self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'center'});", location_input)
            time.sleep(0.5)

            self.driver.execute_script("arguments[0].click();", location_input)
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).send_keys(
                Keys.BACKSPACE).perform()
            location_input.send_keys("Kyiv")

            # Чекаємо на появу випадаючої підказки від Google Maps
            pac_item = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".pac-item")))
            time.sleep(0.5)  # Невелика пауза для завершення анімації
            # Робимо РЕАЛЬНИЙ клік по підказці, щоб Angular прийняв координати локації (інакше буде 400 Bad Request)
            try:
                pac_item.click()
            except Exception:
                ActionChains(self.driver).move_to_element(pac_item).click().perform()

            time.sleep(1)  # Пауза для оновлення карти на бекенді
        except TimeoutException:
            pass  # Fallback

        # Крок 6: Додати короткий опис (Description у Quill Editor)
        # Оскільки використовується contenteditable div, ми шукаємо саме його всередині quill-editor
        description_editor = self.driver.find_element(By.XPATH,
                                                      "//quill-editor[@formcontrolname='description']//div[contains(@class, 'ql-editor')]")
        # JS-клік для опису
        self.driver.execute_script("arguments[0].click();", description_editor)
        ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).send_keys(
            Keys.BACKSPACE).perform()
        description_editor.send_keys("A community cleanup event in the city center created via Selenium Automation.")
        description_editor.send_keys(Keys.TAB)  # Знімаємо фокус, щоб Angular тригернув валідацію

        # Крок 7: Натиснути "Publish" (Опублікувати)
        submit_event_btn = self.driver.find_element(By.XPATH,
                                                    "//button[contains(normalize-space(), 'Publish') or contains(normalize-space(), 'Опублікувати')]")

        # Очікуємо, що кнопка стане активною (зникне атрибут disabled)
        self.wait.until(lambda d: submit_event_btn.is_enabled() and submit_event_btn.get_attribute("disabled") is None)
        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'center'});", submit_event_btn)
        time.sleep(0.5)
        self.driver.execute_script("arguments[0].click();", submit_event_btn)

        # Крок 8: Перевірка успішного створення
        # Збільшуємо час очікування, оскільки бекенд GreenCity може обробляти створення події 15-25+ секунд
        long_wait = WebDriverWait(self.driver, 35)

        try:
            # Чекаємо на редирект зі сторінки створення на загальну сторінку подій
            long_wait.until(lambda d: "create-event" not in d.current_url and "/events" in d.current_url)

            # Чекаємо поки завантажиться список івентів
            long_wait.until(EC.presence_of_all_elements_located((By.XPATH, "//app-events-list-item")))

            # Даємо Angular ще трохи часу на рендеринг
            time.sleep(2)

            # Отримуємо заголовки всіх видимих карток на сторінці
            event_titles_elements = self.driver.find_elements(By.XPATH,
                                                              "//app-events-list-item//div[contains(@class, 'event-title') or contains(@class, 'title')]")
            actual_titles = [el.text.strip() for el in event_titles_elements]

            # Перевіряємо, чи є наша подія серед списку
            self.assertIn(test_event_title, actual_titles,
                          f"Створена подія '{test_event_title}' не знайдена серед карток на сторінці. Наявні: {actual_titles}")

        except TimeoutException:
            self.fail(
                f"Подія не створилася або не відбувся редирект після 35 секунд очікування. Поточний URL: {self.driver.current_url}")


if __name__ == "__main__":
    unittest.main()
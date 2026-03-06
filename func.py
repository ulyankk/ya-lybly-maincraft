import mysql.connector
import pandas as pd
import csv


class Table:
    def __init__(self, db_config, table_name):
        self.db_config = db_config
        self.table_name = table_name
        self.connection = mysql.connector.connect(**db_config)
        self.cursor = self.connection.cursor()
        self.columns = []

        if not self._check_table_exists():
            print(f"Таблица '{self.table_name}' не существует.")
        else:
            self._update_column_names()

    def _check_table_exists(self):
        query = f"SHOW TABLES LIKE '{self.table_name}'"
        self.cursor.execute(query)
        return self.cursor.fetchone() is not None

    def _update_column_names(self):
        query = f"SHOW COLUMNS FROM {self.table_name}"
        self.cursor.execute(query)
        self.columns = [row[0] for row in self.cursor.fetchall()]

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
            print("Соединение закрыто")

    # 1. Вывод конкретного столбца в порядке убывания или возрастания
    def display_column_sorted(self, column_name, order="ASC"):
        """
        Вывод значений конкретного столбца с сортировкой
        :param column_name: название столбца
        :param order: ASC - возрастание, DESC - убывание
        """
        try:
            if column_name not in self.columns:
                print(f"Столбец '{column_name}' не существует в таблице")
                return None

            query = f"SELECT {column_name} FROM {self.table_name} ORDER BY {column_name} {order}"
            self.cursor.execute(query)
            rows = self.cursor.fetchall()

            print(f"\nСтолбец: {column_name} (сортировка: {order})")
            print("-" * 50)
            for row in rows:
                print(row[0])
            print(f"\nВсего значений: {len(rows)}")

            return rows

        except Exception as e:
            print(f"Ошибка при выводе столбца: {e}")
            return None

    # 2. Вывод диапазона строк по ID
    def display_rows_by_id_range(self, start_id, end_id):
        """
        Вывод строк с ID от start_id до end_id
        :param start_id: начальный ID
        :param end_id: конечный ID
        """
        try:
            primary_key = self._find_primary_key() or 'ID_Doctor'

            query = f"SELECT * FROM {self.table_name} WHERE {primary_key} BETWEEN %s AND %s"
            self.cursor.execute(query, (start_id, end_id))
            rows = self.cursor.fetchall()
            column_names = [desc[0] for desc in self.cursor.description]

            df = pd.DataFrame(rows, columns=column_names)

            print(f"\nСтроки с ID от {start_id} до {end_id}:")
            print("-" * 100)
            if len(df) > 0:
                print(df.to_string(index=False))
            else:
                print("Строки не найдены")
            print(f"\nНайдено записей: {len(df)}")

            return df

        except Exception as e:
            print(f"Ошибка при выводе диапазона: {e}")
            return None

    # 3. Удаление диапазона строк по ID
    def delete_rows_by_id_range(self, start_id, end_id):
        """
        Удаление строк с ID от start_id до end_id
        :param start_id: начальный ID
        :param end_id: конечный ID
        :return: количество удаленных строк
        """
        try:
            primary_key = self._find_primary_key() or 'ID_Doctor'

            # Сначала узнаем сколько строк будет удалено
            count_query = f"SELECT COUNT(*) FROM {self.table_name} WHERE {primary_key} BETWEEN %s AND %s"
            self.cursor.execute(count_query, (start_id, end_id))
            count = self.cursor.fetchone()[0]

            if count == 0:
                print(f"Нет строк с ID от {start_id} до {end_id}")
                return 0

            # Подтверждение удаления
            confirm = input(f"Будет удалено {count} строк. Продолжить? (y/n): ")
            if confirm.lower() != 'y':
                print("Удаление отменено")
                return 0

            # Выполняем удаление
            delete_query = f"DELETE FROM {self.table_name} WHERE {primary_key} BETWEEN %s AND %s"
            self.cursor.execute(delete_query, (start_id, end_id))
            self.connection.commit()

            print(f"Удалено {count} строк с ID от {start_id} до {end_id}")
            return count

        except Exception as e:
            print(f"Ошибка при удалении диапазона: {e}")
            self.connection.rollback()
            return 0

    # 4. Вывод структуры таблицы
    def show_table_structure(self):
        """
        Вывод структуры таблицы (поля, типы данных, ключи)
        """
        try:
            # Информация о колонках
            query = f"DESCRIBE {self.table_name}"
            self.cursor.execute(query)
            columns_info = self.cursor.fetchall()

            print(f"\nСтруктура таблицы: {self.table_name}")
            print("=" * 80)
            print(f"{'Поле':<20} {'Тип':<20} {'Null':<10} {'Ключ':<10} {'По умолчанию':<15} {'Дополнительно':<15}")
            print("-" * 80)

            for col in columns_info:
                field, type_, null, key, default, extra = col
                print(f"{field:<20} {type_:<20} {null:<10} {key:<10} {str(default):<15} {extra:<15}")

            # Дополнительная информация о таблице
            self.cursor.execute(f"SHOW TABLE STATUS WHERE Name = '{self.table_name}'")
            status = self.cursor.fetchone()

            if status:
                print("\nДополнительная информация:")
                print(f"Движок: {status[1]}")
                print(f"Кодировка: {status[14]}")
                print(f"Количество записей: {status[4]}")
                print(f"Размер данных: {status[6]} байт")
            print("=" * 80)

            return columns_info

        except Exception as e:
            print(f"Ошибка при выводе структуры: {e}")
            return None

    # 5. Вывод строк содержащих конкретное значение в конкретном столбце
    def search_rows_by_column_value(self, column_name, search_value, exact_match=True):
        """
        Поиск строк по значению в столбце
        :param column_name: название столбца
        :param search_value: значение для поиска
        :param exact_match: True - точное совпадение, False - частичное (LIKE)
        """
        try:
            if column_name not in self.columns:
                print(f"Столбец '{column_name}' не существует")
                return None

            if exact_match:
                query = f"SELECT * FROM {self.table_name} WHERE {column_name} = %s"
                params = (search_value,)
            else:
                query = f"SELECT * FROM {self.table_name} WHERE {column_name} LIKE %s"
                params = (f"%{search_value}%",)

            self.cursor.execute(query, params)
            rows = self.cursor.fetchall()
            column_names = [desc[0] for desc in self.cursor.description]

            df = pd.DataFrame(rows, columns=column_names)

            print(f"\nПоиск: {column_name} {'=' if exact_match else 'содержит'} '{search_value}'")
            print("-" * 100)
            if len(df) > 0:
                print(df.to_string(index=False))
            else:
                print("Строки не найдены")
            print(f"\nНайдено записей: {len(df)}")

            return df

        except Exception as e:
            print(f"Ошибка при поиске: {e}")
            return None

    # 6. Удаление таблицы
    def drop_table(self, confirm=True):
        """
        Удаление таблицы
        :param confirm: запрашивать подтверждение
        """
        try:
            if confirm:
                confirm_input = input(f"Вы уверены, что хотите удалить таблицу '{self.table_name}'? (y/n): ")
                if confirm_input.lower() != 'y':
                    print("Удаление отменено")
                    return False

            query = f"DROP TABLE {self.table_name}"
            self.cursor.execute(query)
            self.connection.commit()
            print(f"Таблица '{self.table_name}' удалена")
            return True

        except Exception as e:
            print(f"Ошибка при удалении таблицы: {e}")
            return False

    # 7. Добавление и удаление нового столбца
    def add_column(self, column_name, data_type, after_column=None):
        """
        Добавление нового столбца
        :param column_name: название столбца
        :param data_type: тип данных (например, 'VARCHAR(100)', 'INT', 'DATE')
        :param after_column: после какого столбца добавить (None - в конец)
        """
        try:
            if column_name in self.columns:
                print(f"Столбец '{column_name}' уже существует")
                return False

            if after_column:
                query = f"ALTER TABLE {self.table_name} ADD COLUMN {column_name} {data_type} AFTER {after_column}"
            else:
                query = f"ALTER TABLE {self.table_name} ADD COLUMN {column_name} {data_type}"

            self.cursor.execute(query)
            self.connection.commit()
            self._update_column_names()
            print(f"Столбец '{column_name}' типа '{data_type}' добавлен")
            return True

        except Exception as e:
            print(f"Ошибка при добавлении столбца: {e}")
            return False

    def drop_column(self, column_name, confirm=True):
        """
        Удаление столбца
        :param column_name: название столбца
        :param confirm: запрашивать подтверждение
        """
        try:
            if column_name not in self.columns:
                print(f"Столбец '{column_name}' не существует")
                return False

            if column_name == self._find_primary_key():
                print("Нельзя удалить первичный ключ")
                return False

            if confirm:
                confirm_input = input(f"Удалить столбец '{column_name}'? Все данные будут потеряны. (y/n): ")
                if confirm_input.lower() != 'y':
                    print("Удаление отменено")
                    return False

            query = f"ALTER TABLE {self.table_name} DROP COLUMN {column_name}"
            self.cursor.execute(query)
            self.connection.commit()
            self._update_column_names()
            print(f"Столбец '{column_name}' удален")
            return True

        except Exception as e:
            print(f"Ошибка при удалении столбца: {e}")
            return False

    # 8. Экспорт и импорт таблицы в CSV
    def export_to_csv(self, filename=None):
        """
        Экспорт таблицы в CSV файл
        :param filename: имя файла (если None, используется имя таблицы)
        """
        try:
            if not filename:
                filename = f"{self.table_name}_export.csv"

            # Получаем все данные
            query = f"SELECT * FROM {self.table_name}"
            self.cursor.execute(query)
            rows = self.cursor.fetchall()
            column_names = [desc[0] for desc in self.cursor.description]

            # Запись в CSV
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(column_names)
                writer.writerows(rows)

            print(f"Таблица экспортирована в файл: {filename}")
            print(f"Экспортировано записей: {len(rows)}")
            return True

        except Exception as e:
            print(f"Ошибка при экспорте: {e}")
            return False

    def import_from_csv(self, filename, clear_existing=True):
        """
        Импорт данных из CSV файла в таблицу
        :param filename: имя CSV файла
        :param clear_existing: очищать ли существующие данные
        """
        try:
            # Чтение CSV файла
            with open(filename, 'r', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile)
                headers = next(reader)  # Первая строка - заголовки
                rows = list(reader)

            # Проверка существования колонок
            for header in headers:
                if header not in self.columns and header != self._find_primary_key():
                    print(f"Колонка '{header}' не существует в таблице")
                    return False

            # Очистка таблицы если нужно
            if clear_existing:
                confirm = input(f"Очистить таблицу перед импортом? (y/n): ")
                if confirm.lower() == 'y':
                    self.cursor.execute(f"TRUNCATE TABLE {self.table_name}")
                    self.connection.commit()
                    print("Таблица очищена")

            # Вставка данных
            columns = ','.join(headers)
            placeholders = ','.join(['%s'] * len(headers))
            query = f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders})"

            imported = 0
            for row in rows:
                try:
                    self.cursor.execute(query, row)
                    imported += 1
                except Exception as e:
                    print(f"Ошибка при импорте строки {imported + 1}: {e}")

            self.connection.commit()
            print(f"Импортировано строк: {imported} из {len(rows)}")
            return True

        except Exception as e:
            print(f"Ошибка при импорте: {e}")
            self.connection.rollback()
            return False

    def _find_primary_key(self):
        """Определение первичного ключа таблицы"""
        try:
            self.cursor.execute(f"SHOW KEYS FROM {self.table_name} WHERE Key_name = 'PRIMARY'")
            result = self.cursor.fetchone()
            if result:
                return result[4]
        except:
            pass
        return None


# Пример использования
if __name__ == "__main__":
    # Используем конфиг из первого задания
    db_config = {
        'host': 'srv221-h-st.jino.ru',
        'user': 'j30084097_137',
        'password': 'Gruppa137',
        'database': 'j30084097_137',
        'port': 3306
    }

    # Создаем объект для работы с таблицей Doctor
    db = Table(db_config, "Doctor")

    # 1. Вывод столбца с сортировкой
    db.display_column_sorted("LastName", "DESC")

    # 2. Вывод диапазона строк
    db.display_rows_by_id_range(1, 10)

    # 3. Удаление диапазона (закомментировано для безопасности)
    # db.delete_rows_by_id_range(100, 105)

    # 4. Структура таблицы
    db.show_table_structure()

    # 5. Поиск по значению
    db.search_rows_by_column_value("Specialty", "ЛОР")
    db.search_rows_by_column_value("LastName", "Доктор", exact_match=False)

    # 6. Удаление таблицы (осторожно!)
    # db.drop_table()

    # 7. Добавление/удаление столбцов
    # db.add_column("birth_date", "DATE", after_column="LastName")
    # db.drop_column("birth_date")

    # 8. Экспорт/импорт CSV
    db.export_to_csv("doctors_backup.csv")
    # db.import_from_csv("doctors_backup.csv", clear_existing=False)

    db.close()
import mysql.connector
from mysql.connector import Error


class Database:
    def __init__(self, host, user, password, database, port=3306):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.port = port
        self.connection = None
        self.cursor = None

    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                port=self.port
            )
            self.cursor = self.connection.cursor(dictionary=True)
            print("Подключено к базе данных")
            return True
        except Error as e:
            print(f"Ошибка подключения: {e}")
            return False

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        print("Соединение закрыто")

    def create_table_doctors(self):
        query = """
        CREATE TABLE IF NOT EXISTS Doctor (
            ID_Doctor INT AUTO_INCREMENT PRIMARY KEY,
            LastName VARCHAR(100) NOT NULL,
            FirstName VARCHAR(100) NOT NULL,
            MiddleName VARCHAR(100),
            Specialty VARCHAR(100),
            Room VARCHAR(20),
            Phone VARCHAR(20),
            ID_Department INT,
            ID_Specialization INT
        )
        """
        try:
            self.cursor.execute(query)
            self.connection.commit()
            print("Таблица Doctor создана")
            return True
        except Error as e:
            print(f"Ошибка создания таблицы: {e}")
            return False

    def create(self, table, data):
        columns = ', '.join(data.keys())
        values = ', '.join(['%s'] * len(data))
        query = f"INSERT INTO {table} ({columns}) VALUES ({values})"

        try:
            self.cursor.execute(query, tuple(data.values()))
            self.connection.commit()
            return self.cursor.lastrowid
        except Error as e:
            print(f"Ошибка при создании: {e}")
            self.connection.rollback()
            return None

    def read(self, table, condition=None, params=None):
        query = f"SELECT * FROM {table}"
        if condition:
            query += f" WHERE {condition}"

        try:
            self.cursor.execute(query, params or ())
            return self.cursor.fetchall()
        except Error as e:
            print(f"Ошибка при чтении: {e}")
            return None

    def update(self, table, data, condition, params=None):
        set_clause = ', '.join([f"{key}=%s" for key in data.keys()])
        query = f"UPDATE {table} SET {set_clause} WHERE {condition}"
        all_params = tuple(data.values()) + (params or ())

        try:
            self.cursor.execute(query, all_params)
            self.connection.commit()
            return self.cursor.rowcount > 0
        except Error as e:
            print(f"Ошибка при обновлении: {e}")
            self.connection.rollback()
            return False

    def delete(self, table, condition, params=None):
        query = f"DELETE FROM {table} WHERE {condition}"

        try:
            self.cursor.execute(query, params or ())
            self.connection.commit()
            return self.cursor.rowcount > 0
        except Error as e:
            print(f"Ошибка при удалении: {e}")
            self.connection.rollback()
            return False

    def execute(self, query, params=None):
        try:
            self.cursor.execute(query, params or ())
            self.connection.commit()
            return True
        except Error as e:
            print(f"Ошибка выполнения запроса: {e}")
            self.connection.rollback()
            return False

    def fetch(self, query, params=None):
        try:
            self.cursor.execute(query, params or ())
            return self.cursor.fetchall()
        except Error as e:
            print(f"Ошибка выполнения запроса: {e}")
            return None
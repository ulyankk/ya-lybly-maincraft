from pz3 import DB_CONFIG
from classes import Database


def main():
    # Создание экземпляра и подключение
    db = Database(**DB_CONFIG)

    if db.connect():
        # Создание таблицы
        db.create_table_doctors()

        # Пример CREATE
        doctor1 = {
            'LastName': 'Докторов',
            'FirstName': 'Доктор',
            'MiddleName': 'Докторович',
            'Specialty': 'ЛОР',
            'Room': '101',
            'Phone': 'NULL',
            'ID_Department': 3,
            'ID_Specialization': 3
        }

        doctor_id = db.create('Doctor', doctor1)
        if doctor_id:
            print(f"Доктор добавлен с ID: {doctor_id}")

        # Пример READ
        doctors = db.read('Doctor')
        if doctors:
            print("\nСписок всех докторов:")
            for doctor in doctors:
                print(doctor)

        # Пример UPDATE
        update_data = {'Room': '202', 'Phone': '+7-123-456-78-90'}
        if db.update('Doctor', update_data, 'ID_Doctor = %s', (doctor_id,)):
            print(f"\nДоктор с ID {doctor_id} обновлен")

        # Пример DELETE (закомментировано для безопасности)
        # if db.delete('Doctor', 'ID_Doctor = %s', (doctor_id,)):
        #     print(f"Доктор с ID {doctor_id} удален")

        # Пример произвольного запроса
        result = db.fetch("SELECT * FROM Doctor WHERE Specialty = %s", ('ЛОР',))
        if result:
            print("\nЛОР-врачи:")
            for doctor in result:
                print(doctor)

        # Закрытие соединения
        db.close()
    else:
        print("Не удалось подключиться к базе данных")


if __name__ == "__main__":
    main()
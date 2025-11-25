import customtkinter as ctk
import tkinter.messagebox as tkmb
from sqlalchemy import create_engine, text
import os

# === Настройка GUI ===
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.geometry("400x400")
app.title("Окно авторизации")

# === Подключение к БД ===
db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "user.db")
engine = create_engine(f"sqlite:///{db_path}")

def get_user_by_login(login):
    """Возвращает словарь с данными пользователя или None"""
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT fio, login, password, role_id FROM users WHERE login = :login"),
            {"login": login}
        ).fetchone()
        if result:
            return {
                "fio": result[0],
                "login": result[1],
                "password": result[2],
                "role_id": result[3]
            }
    return None

def login():
    login_input = user_entry.get().strip()
    password_input = user_pass.get()

    if not login_input or not password_input:
        tkmb.showerror("Ошибка", "Пожалуйста, введите логин и пароль")
        return

    user = get_user_by_login(login_input)

    if user and user["password"] == password_input:
        role_names = {1: "Администратор", 2: "Менеджер", 3: "Авторизованный клиент"}
        role_name = role_names.get(user["role_id"], "Неизвестная роль")

        tkmb.showinfo(
            title="Успешно",
            message=f"Добро пожаловать, {user['fio']}!\nВаша роль: {role_name}"
        )

        # Открываем новое окно (можно передать роль для дальнейшей логики)
        open_main_window(user["fio"], role_name)

    else:
        tkmb.showerror("Ошибка авторизации", "Неверный логин или пароль")

def open_main_window(fio, role):
    """Пример главного окна после входа"""
    main_win = ctk.CTkToplevel(app)
    main_win.title("Главная")
    main_win.geometry("500x300")
    ctk.CTkLabel(main_win, text=f"Вы вошли как: {fio}", font=("Arial", 16)).pack(pady=20)
    ctk.CTkLabel(main_win, text=f"Роль: {role}", font=("Arial", 14)).pack(pady=10)


# === Элементы интерфейса ===
label = ctk.CTkLabel(app, text="Страница авторизации", font=("Arial", 18))
label.pack(pady=20)

frame = ctk.CTkFrame(master=app)
frame.pack(pady=80, padx=40, fill='both', expand=True)

user_entry = ctk.CTkEntry(master=frame, placeholder_text="Логин")
user_entry.pack(pady=12, padx=10)

user_pass = ctk.CTkEntry(master=frame, placeholder_text="Пароль", show="*")
user_pass.pack(pady=12, padx=10)

button = ctk.CTkButton(master=frame, text='Авторизоваться', command=login)
button.pack(pady=12, padx=10)


app.mainloop()
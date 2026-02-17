import secrets
import string

def generate_password(length: int = 8) -> str:
    if length < 3:
        raise ValueError("Пароль слишком короткий")

    letters = string.ascii_letters        # a-zA-Z
    digits = string.digits                # 0-9
    symbols = "!@#$%^&*()_+-="             # можно кастомизировать

    # 1. Гарантируем обязательные символы
    password_chars = [
        secrets.choice(letters),
        secrets.choice(digits),
        secrets.choice(symbols),
    ]

    # 2. Общий пул
    all_chars = letters + digits + symbols

    # 3. Добиваем до нужной длины
    for _ in range(length - len(password_chars)):
        password_chars.append(secrets.choice(all_chars))

    # 4. Перемешиваем
    secrets.SystemRandom().shuffle(password_chars)

    return "".join(password_chars)

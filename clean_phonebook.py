import csv
import re
from pprint import pprint

def split_full_name(full_name):
    """Разбивает ФИО на lastname, firstname, surname."""
    parts = full_name.strip().split()
    if len(parts) == 0:
        return "", "", ""
    lastname = parts[0]
    firstname = parts[1] if len(parts) >= 2 else ""
    surname = parts[2] if len(parts) >= 3 else ""
    return lastname, firstname, surname

def normalize_phone(phone):
    """
    Приводит телефон к виду:
      +7(999)999-99-99
      или +7(999)999-99-99 доб.1234

    Логика:
      1. Вытаскиваем добавочный номер (доб, ext, x, # и т.п.) и сохраняем цифры.
      2. Из оставшейся строки оставляем только цифры и плюс.
      3. Нормализуем к +7 и ровно 10 цифр.
      4. Форматируем как +7(XXX)XXX-XX-XX.
    """
    phone = phone.strip()

    # 1. Ищем добавочный номер
    ext_match = re.search(r'(?:доб|ext|x|#)\s*?(\d+)', phone, flags=re.IGNORECASE)
    extension = ""
    if ext_match:
        ext_digits = ext_match.group(1)
        extension = f" доб.{ext_digits}"
        # Удаляем часть с добавочным
        phone = re.sub(r'(?:доб|ext|x|#)\s*?\d+', '', phone, flags=re.IGNORECASE).strip()

    # 2. Оставляем только цифры и плюс
    digits = re.sub(r'[^\d+]', '', phone)

    # 3. Нормализуем к +7xxxxxxxxxx
    if digits.startswith('8'):
        digits = '+7' + digits[1:]
    elif digits.startswith('7') and len(digits) == 11:
        digits = '+' + digits
    elif not digits.startswith('+7') and digits.startswith('7') and len(digits) >= 10:
        digits = '+' + digits

    # Проверка: должно быть ровно +7 и 10 цифр
    if not re.fullmatch(r'\+7\d{10}', digits):
        # Если не получилось собрать корректный номер — возвращаем как есть,
        # чтобы не портить данные, но это будет видно при проверке
        return phone

    # 4. Форматируем: +7(XXX)XXX-XX-XX
    code = digits[2:5]          # 999
    part1 = digits[5:8]         # 999
    part2 = digits[8:10]        # 99
    part3 = digits[10:]         # пусто, потому что ровно 10 цифр после +7
    formatted = f"+7({code}){part1}-{part2}"

    return formatted + extension

# Читаем исходный CSV
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

# Пропускаем заголовок, если он есть (но не пишем его в результат)
if contacts_list and len(contacts_list[0]) >= 7:
    first_row = contacts_list[0]
    if first_row[0].lower() in ["lastname", "фамилия", "last name"]:
        contacts_list = contacts_list[1:]

cleaned_contacts = []

for row in contacts_list:
    while len(row) < 5:
        row.append("")

    raw_name = row[0]
    organization = row[1]
    position = row[2]
    phone_raw = row[3]
    email = row[4]

    lastname, firstname, surname = split_full_name(raw_name)
    new_phone = normalize_phone(phone_raw)

    cleaned_row = [lastname, firstname, surname, organization, position, new_phone, email]
    cleaned_contacts.append(cleaned_row)

# Объединение дублей по Фамилии + Имени
merged_contacts = {}
for row in cleaned_contacts:
    lastname, firstname, surname, org, pos, phone, email = row
    key = (lastname.strip().lower(), firstname.strip().lower())

    if key not in merged_contacts:
        merged_contacts[key] = {
            "lastname": lastname,
            "firstname": firstname,
            "surname": surname,
            "organization": org,
            "position": pos,
            "phone": phone,
            "email": email
        }
    else:
        existing = merged_contacts[key]
        if not existing["surname"] and surname:
            existing["surname"] = surname
        if not existing["organization"] and org:
            existing["organization"] = org
        if not existing["position"] and pos:
            existing["position"] = pos
        if not existing["phone"] and phone:
            existing["phone"] = phone
        if not existing["email"] and email:
            existing["email"] = email

# Формируем итоговый список: ТОЛЬКО данные, без заголовка
final_contacts_list = []
for v in merged_contacts.values():
    final_contacts_list.append([
        v["lastname"],
        v["firstname"],
        v["surname"],
        v["organization"],
        v["position"],
        v["phone"],
        v["email"]
    ])

pprint(final_contacts_list)

# Сохраняем в итоговый CSV
with open("phonebook.csv", "w", encoding="utf-8", newline="") as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(final_contacts_list)

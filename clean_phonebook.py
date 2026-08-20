import csv
import re
from pprint import pprint

with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

header = []
if contacts_list and len(contacts_list[0]) >= 7 and contacts_list[0][0].lower() == "lastname":
    header = contacts_list[0]
    contacts_list = contacts_list[1:]


def normalize_name_part(name):

    return name.strip()


def split_full_name(full_name):
    """
    На входе может быть:
      - "Фамилия Имя Отчество"
      - "Фамилия И. О."
      - "Фамилия Имя" (без отчества)
    Мы хотим получить (lastname, firstname, surname)
    """
    parts = full_name.strip().split()
    if len(parts) == 3:
        return parts[0], parts[1], parts[2]
    elif len(parts) == 2:
        # Фамилия + Имя, отчества нет
        return parts[0], parts[1], ""
    elif len(parts) >= 1:
        # Только фамилия или что-то странное — считаем фамилией, остальное пустое
        return parts[0], "", ""
    else:
        return "", "", ""


def normalize_phone(phone):
    """
    Приводим телефон к формату:
      +7(999)999-99-99
      или +7(999)999-99-99 доб.9999
    """
    # Удаляем всё, кроме цифр, + и слова доб
    clean = phone.strip()

    # Ищем добавочный номер (доб.123 или доб 123 и т.п.)
    ext_match = re.search(r'доб\.?\s*(\d+)', clean, flags=re.IGNORECASE)
    extension = ""
    if ext_match:
        extension = " доб." + ext_match.group(1)
        # Убираем часть с добавочным из основной строки
        clean = re.sub(r'доб\.?\s*\d+', '', clean, flags=re.IGNORECASE).strip()

    # Оставляем только цифры и плюс
    digits = re.sub(r'[^\d+]', '', clean)

    # Если начинается с 8, заменяем на +7
    if digits.startswith('8'):
        digits = '+7' + digits[1:]
    elif not digits.startswith('+7'):
        # Если нет +7 и не 8 — пробуем добавить +7 (если цифр 11)
        if len(digits) == 11 and digits[0] == '7':
            digits = '+' + digits
        elif len(digits) == 10:
            digits = '+7' + digits


    if re.match(r'^\+7\d{10}$', digits):
        # Форматируем: +7(999)123-45-67
        country = digits[:2]  # +7
        code = digits[2:5]  # 999
        part1 = digits[5:8]  # 123
        part2 = digits[8:10]  # 45
        part3 = digits[10:]  # 67
        formatted = f"{country}({code}){part1}-{part2}{part3}"
        return formatted + extension
    else:

        return phone



cleaned_contacts = []
for row in contacts_list:

    while len(row) < 7:
        row.append("")

    raw_name = row[0]

    if len(raw_name.split()) >= 2 and row[1] == "" and row[2] == "":
        lastname, firstname, surname = split_full_name(raw_name)
        organization = row[3]
        position = row[4]
        phone = row[5]
        email = row[6]
    else:

        lastname = normalize_name_part(row[0])
        firstname = normalize_name_part(row[1])
        surname = normalize_name_part(row[2])
        organization = row[3]
        position = row[4]
        phone = row[5]
        email = row[6]

    new_phone = normalize_phone(phone)

    cleaned_row = [lastname, firstname, surname, organization, position, new_phone, email]
    cleaned_contacts.append(cleaned_row)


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


final_contacts_list = []
if header:
    final_contacts_list.append(header)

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


with open("phonebook.csv", "w", encoding="utf-8", newline="") as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(final_contacts_list)

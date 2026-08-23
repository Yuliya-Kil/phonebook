import csv
import re
from pprint import pprint

def split_full_name(full_name):
    parts = full_name.strip().split()
    if len(parts) == 0:
        return "", "", ""
    lastname = parts[0]
    firstname = parts[1] if len(parts) >= 2 else ""
    surname = parts[2] if len(parts) >= 3 else ""
    return lastname, firstname, surname

def normalize_phone(phone):
    phone = phone.strip()

    # 1. Сначала вытаскиваем добавочный номер (и запоминаем его)
    ext_match = re.search(r'(?:доб|ext|x|#)\s*?(\d+)', phone, flags=re.IGNORECASE)
    extension = ""
    if ext_match:
        ext_digits = ext_match.group(1)
        extension = f" доб.{ext_digits}"
        # Удаляем часть с добавочным из строки
        phone = re.sub(r'(?:доб|ext|x|#)\s*?\d+', '', phone, flags=re.IGNORECASE).strip()

    # Убираем любые скобки, которые могли остаться вокруг добавочного
    phone = re.sub(r'\s*\([^)]*\)', '', phone)

    # 2. Оставляем только цифры и плюс
    digits = re.sub(r'[^\d+]', '', phone)

    # 3. Нормализуем к +7xxxxxxxxxx
    if digits.startswith('8'):
        digits = '+7' + digits[1:]
    elif digits.startswith('7') and len(digits) == 11:
        digits = '+' + digits
    elif not digits.startswith('+7') and digits.startswith('7') and len(digits) >= 10:
        digits = '+' + digits

    # Если нет плюса, но есть 11 цифр, начинающиеся с 7 — тоже делаем +7
    if not digits.startswith('+') and len(digits) == 11 and digits[0] == '7':
        digits = '+' + digits

    # 4. Теперь самое важное: мы НЕ отказываемся от номера, если цифр меньше 10.
    # Мы просто форматируем то, что есть.
    if digits.startswith('+7'):
        core = digits[2:]  # все цифры после +7

        # Разбиваем core на части для формата +7(XXX)XXX-XX-XX
        code = core[0:3] if len(core) >= 3 else core[0:]
        part1 = core[3:6] if len(core) >= 6 else core[3:]
        part2 = core[6:8] if len(core) >= 8 else core[6:]
        part3 = core[8:10] if len(core) >= 10 else core[8:]

        formatted_parts = [code]
        if part1: formatted_parts.append(part1)
        if part2: formatted_parts.append(part2)
        if part3: formatted_parts.append(part3)

        # Собираем с дефисами между частями (но не после кода в скобках)
        # Формат: +7(код)часть1-часть2-часть3
        middle = "-".join(p for p in [part1, part2, part3] if p)
        formatted = f"+7({code}){middle}"

        return formatted + extension
    else:
        # Если вообще нет +7 — возвращаем как есть
        return phone

# Читаем исходный CSV
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

# Пропускаем заголовок, если он есть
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

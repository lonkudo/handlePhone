# country_list = ['bd','in','ksa','mx','pk','vn']
from country_info import country_info
import random
import os
import math
import shutil
from collections import Counter
import re
from openpyxl import load_workbook

def concat_unique_phones(folder_path, country_len):
    all_phones = []
    excluded_files = {'all.txt', 'statistic.txt', 'repeated.txt'}

    for file in os.listdir(folder_path):
        if file.endswith('.txt') and file not in excluded_files:
            with open(os.path.join(folder_path, file), 'r', encoding='utf-8') as f:
                for line in f:
                    number = line.strip()
                    if number.isdigit() and len(number) == country_len:
                        all_phones.append(number)

    # Count occurrences
    phone_counts = Counter(all_phones)
    unique_phones = set(phone_counts.keys())
    repeated_phones = [phone for phone, count in phone_counts.items() if count > 1]

    # Write unique numbers to all.txt
    with open(os.path.join(folder_path, 'all.txt'), 'w', encoding='utf-8') as out_file:
        for phone in unique_phones:
            out_file.write(f"{phone}\n")

    # Write repeated numbers to repeated.txt
    with open(os.path.join(folder_path, 'repeated.txt'), 'w', encoding='utf-8') as rep_file:
        for phone in repeated_phones:
            rep_file.write(f"{phone}\n")

    # Write statistics
    with open(os.path.join(folder_path, 'statistic.txt'), 'w', encoding='utf-8') as stat_file:
        stat_file.write(f"Total phones (with duplicates): {len(all_phones)}\n")
        stat_file.write(f"Unique phones: {len(unique_phones)}\n")
        stat_file.write(f"Repeated phones: {len(repeated_phones)}\n")

    print("Done. Check all.txt, repeated.txt, and statistic.txt")

def split_txt_file_by_count(file_path, lines_per_file, output_prefix='part_'):

    if not os.path.isfile(file_path):
        print(f"File not found: {file_path}")
        return

    # Read all lines from the file
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = [line.rstrip('\n') for line in f if line.strip()]

    total_lines = len(lines)
    total_parts = math.ceil(total_lines / lines_per_file)
    output_folder = os.path.dirname(file_path)

    for i in range(total_parts):
        start = i * lines_per_file
        end = start + lines_per_file
        part_lines = lines[start:end]

        output_file = os.path.join(output_folder, f"{output_prefix}{i + 1}.txt")
        with open(output_file, 'w', encoding='utf-8') as out:
            for line in part_lines:
                out.write(line + '\n')

    print(f"Split into {total_parts} parts.")


# split_txt_file_by_count('handlePhone/ph/all.txt', 200000, 'ph_to_user_')

def unique_all():
    for item in country_info:
        concat_unique_phones(os.path.join("handlePhone", item['country']), item['len'])

def unique_one(country):
    info = next((item for item in country_info if item['country'] == country), None)
    concat_unique_phones(os.path.join("handlePhone", info['country']), info['len'])


def new_file(country):
    # Get phone length rule for the country
    root_dir = os.path.dirname(os.path.realpath(__file__))
    base_path = os.path.join(root_dir, country)
    new_path = os.path.join(base_path, 'new')
    all_path = os.path.join(base_path, 'all.txt')
    stat_path = os.path.join(new_path, 'statistic.txt')
    new_added_path = os.path.join(base_path, 'new.txt')  # <-- save new records

    info = next((item for item in country_info if item['country'] == country), None)
    if not info:
        print(f"No country info found for {country}")
        return

    phone_len = info['len']

    # Load existing all.txt
    background_set = set()
    if os.path.exists(all_path):
        with open(all_path, 'r', encoding='utf-8') as f:
            background_set = {
                line.strip()
                for line in f
                if line.strip().isdigit() and len(line.strip()) == phone_len
            }

    # Read all new .txt files (but not system files)
    new_records = []
    files_to_move = []

    for file in os.listdir(new_path):
        if file.endswith('.txt') and file not in {'all.txt', 'statistic.txt'}:
            file_path = os.path.join(new_path, file)
            files_to_move.append(file_path)

            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    number = line.strip()
                    if number.isdigit() and len(number) == phone_len:
                        new_records.append(number)

    # calculate sets
    frontground_count = len(new_records)
    new_set = set(new_records)
    newly_added = new_set - background_set
    repetition = new_set & background_set

    # merge and overwrite all.txt
    updated_set = background_set | newly_added
    with open(all_path, 'w', encoding='utf-8') as f:
        for phone in sorted(updated_set):
            f.write(phone + '\n')

    # write new.txt (shuffled)
    newly_added_list = list(newly_added)
    random.shuffle(newly_added_list)

    with open(new_added_path, 'w', encoding='utf-8') as f:
        for phone in newly_added_list:
            f.write(phone + '\n')

    # ---- update statistic.txt with more details ----
    with open(stat_path, 'w', encoding='utf-8') as f:
        f.write("===== Statistic Report =====\n")
        f.write(f"Country: {country}\n")
        f.write(f"Phone Digit Length: {phone_len}\n\n")

        f.write(f"Total new records scanned: {frontground_count}\n")
        f.write(f"Background existing count: {len(background_set)}\n")
        f.write(f"Duplicate (already existed): {len(repetition)}\n")
        f.write(f"New records added: {len(newly_added)}\n\n")


    # Move new files back to base folder
    for file_path in files_to_move:
        shutil.move(file_path, os.path.join(base_path, os.path.basename(file_path)))

    print(f"Processed {len(files_to_move)} files.")
    print(f"New (shuffled) → {new_added_path}")
    print(f"Statistic → {stat_path}")

def isSelect(phone, info):
    if not phone.isdigit() or len(phone) != info['len']:
        return False
    if info['mode'] == 'all':
        return True
    if info['mode'] == 'select':
        return any(phone.startswith(info['country_code'] + prefix) for prefix in info['prefix'])
    if info['mode'] == 'remove':
        return not any(phone.startswith(info['country_code'] + prefix) for prefix in info['prefix'])
    return False

def split_and_save(phone_list, output_dir, prefix='select_', split_count=10000):
    total_parts = math.ceil(len(phone_list) / split_count)
    for i in range(total_parts):
        start = i * split_count
        end = start + split_count
        part = phone_list[start:end]

        output_file = os.path.join(output_dir, f"{prefix}{i + 1}.txt")
        with open(output_file, 'w', encoding='utf-8') as f:
            for phone in part:
                f.write(phone + '\n')

def selectData(country, file, split_count=0):
    root_dir = os.path.dirname(os.path.realpath(__file__))
    base_path = os.path.join(root_dir, country)
    file_path = os.path.join(base_path, file)

    select_path = os.path.join(base_path, 'select')
    os.makedirs(select_path, exist_ok=True)

    select_output = os.path.join(select_path, 'select.txt')
    select_statistic = os.path.join(select_path, 'statistic.txt')
    filename = file.split('.')[0]

    if not os.path.isfile(file_path):
        print(f"File not found: {file}")
        return

    info = next((item for item in country_info if item['country'] == country), None)
    if not info:
        print(f"No config for country: {country}")
        return

    phones = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            phone = line.strip()
            if isSelect(phone, info):
                phones.append(phone)

    if split_count > 0:
        split_and_save(phones, select_path, prefix=f"{filename}_select_", split_count=split_count)
    else:
        with open(select_output, 'w', encoding='utf-8') as f:
            for phone in phones:
                f.write(phone + '\n')
    # Write statistics
    with open(select_statistic, 'w', encoding='utf-8') as f:
        f.write(f"Selected count: {len(phones)}\n")

    print(f"Selected {len(phones)} phones. Output: {select_output}")


def xlsx_to_txt(folder_path, numberReg):
    """
    将 folder_path 目录下所有 .xlsx 文件中的匹配 numberReg 的单元格
    抽取出来，并输出到同名 .txt 文件中（每行一个匹配）
    """

    # 编译正则表达式，提高性能
    pattern = re.compile(numberReg)

    # 遍历文件夹
    for file in os.listdir(folder_path):
        if not file.lower().endswith(".xlsx"):
            continue

        xlsx_path = os.path.join(folder_path, file)
        txt_path = os.path.join(folder_path, file.replace(".xlsx", ".txt"))

        print(f"Processing: {xlsx_path}")

        workbook = load_workbook(xlsx_path, data_only=True)
        matched_cells = []

        # 遍历所有 sheet
        for sheet in workbook.worksheets:
            for row in sheet.iter_rows(values_only=True):
                for cell in row:
                    if cell is None:
                        continue
                    cell_str = str(cell)
                    if pattern.search(cell_str):  # 匹配正则
                        matched_cells.append(cell_str)

        # 输出到 txt
        with open(txt_path, "w", encoding="utf-8") as f:
            for item in matched_cells:
                f.write(item + "\n")

        print(f"Saved → {txt_path}\n")

    print("All files processed.")


# unique_all()
# unique_one('in')
# new_file('in')
# split_txt_file_by_count(r'C:\Users\ASUS\PycharmProjects\Trade\handlePhone\ph\part_5.txt',20000)
# selectData('in',"hindu.txt",100000)
# xlsx_to_txt('handlePhone/in', r"^91[0-9]\d{9}$")


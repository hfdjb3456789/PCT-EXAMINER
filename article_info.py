import os
import pdfplumber
import re

def extract_text_from_table(cell):
    if cell is not None:
        text = str(cell)
        if text:
            return text
    return ""

def find_review_period_cell(page):
    review_period_cell = None
    for table in page.extract_tables():
        for row in table:
            for cell in row:
                text = extract_text_from_table(cell)
                if "文件信息" in text or "案件附加状态" in text or "审查期限" in text:
                    review_period_cell = cell
                    break
            if review_period_cell is not None:
                break
        if review_period_cell is not None:
            break
    return review_period_cell

def article_info_files(directory):
    new_text = ""
    all_matches = []  # 保存所有匹配项
    for file in os.listdir(directory):
        if file.lower().endswith(".pdf") and "案件信息" in file:
            with pdfplumber.open(os.path.join(directory, file)) as pdf:
                for page in pdf.pages:
                    review_period_cell = find_review_period_cell(page)
                    if review_period_cell is not None:
                        found_review_period = False
                        for table in page.extract_tables():
                            for row in table:
                                if found_review_period:
                                    for cell in row:
                                        text = extract_text_from_table(cell)
                                        #print(text)
                                        pattern = r'.+ - .+'
                                        matches = re.findall(pattern, text)
                                        all_matches.extend(matches)
                                for cell in row:
                                    if cell == review_period_cell:
                                        found_review_period = True
                                        break
    return all_matches

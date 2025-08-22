import os
import re
import tkinter as tk
from tkinter import filedialog
import pdfplumber
from related_info import related_info_files
from figure_extractor import figure_extractor_files
from abstract_extractor import abstract_extractor_files
from datetime import datetime
from article_info import article_info_files
from img_extractor import IMGExtractor
from prompt import citation_inter_exam

def check_article_info41(text):
    match = re.search(r"主题的分类([\s\S]*?)检索领域", text)
    if match:
        article_info41 = match.group(1).strip()
        return article_info41

def check_article_info42(text):
    match = re.search(r"检索领域([\s\S]*?)在国际检索时查阅", text)
    if match:
        article_info42 = match.group(1).strip()
        return article_info42

def check_article_info43(text):
    match = re.search(r"如使用\）\)([\s\S]*?)C\.", text)
    if match:
        article_info43 = match.group(1).strip()
        return article_info43


def check_format41(text):
    parts = text.split('；')
    errors = []
    pattern = re.compile(r"[A-Z][0-9]{2}[A-Z]\d+/\d+")

    for part in parts:
        if not pattern.search(part.strip()):
            errors.append(part.strip())

    if errors:
        article_check411 = "IPC小类填写错误"
    else:
        article_check411 = "IPC小类填写正确"

    return article_check411  # 添加了返回语句

#获取主题的分类或检索领域中的符合检索的最低限度文献的格式
def check_format412(text):
    pattern421 = re.compile(r"[A-Z][0-9]{2}[A-Z]")
    field_ipc = re.findall(pattern421,text)
    return field_ipc

#检索领域格式检查
def check_format422(text):
    separators = '； ，;,'  # 合并分隔符为一个字符串
    parts = re.split('[' + separators + ']', text)  # 使用正则表达式分割字符串
    errors = []
    pattern = re.compile(r"[A-Z][0-9]{2}[A-Z]")

    for part in parts:
        if not pattern.search(part.strip()):
            errors.append(part.strip())

    if errors:
        article_check422 = "主题的分类填写错误"
    else:
        article_check422 = "主题的分类填写正确"

    return article_check422  # 添加了返回语句

#检查检索领域中分类号小类是否填错位置
def check_article_info423(text):
    match = re.search(r"和分类号\)([\s\S]*?)包含在检索领域中的", text)
    if match:
        article_info423 = match.group(1).strip()
        return article_info423

def check_article_info51(text):
    match1 = re.search(r"指明相关段落 相关的权利要求([\s\S]*?)其余文件在C栏的续页中列出", text)
    if "见同族专利附件。\n✓ ✓" in text:
        match2 = re.search(r"受权官员[\s\S]*?指明相关段落 相关的权利要求([\s\S]*?)PCT/ISA/210", text)
    else:
        match2 = None

    article_info51 = ""

    if match1:
        article_info51 += match1.group(1).strip()
    if match2:
        article_info51 += match2.group(1).strip()

    return article_info51

def check_article_info511(directory):
    # 假设 citation_inter 是一个包含文本的字符串
    citation_inter = citation_inter_exam(directory)
    matches = []
    for match in re.finditer(r"(D\d).*公开.*[(（]参见(.*?)[)）]", citation_inter, re.DOTALL):
        match1 = match.group(1).strip()  # 第一个括号内的内容
        match2 = match.group(2).strip()  # 第二个括号内的内容
        matches.append((match1, match2))
        print(matches)
    return matches

def check_article_info512(directory):
    # 假设 citation_inter 是一个包含文本的字符串
    citation_inter = citation_inter_exam(directory)
    matches = []
    for match in re.finditer(r"(D\d)\s?[:：]\s?(.+?)\n", citation_inter, re.DOTALL):
        match1 = match.group(1).strip()  # 第一个括号内的内容
        match2 = match.group(2).strip()  # 第二个括号内的内容
        matches.append((match1, match2))
        print(matches)
    return matches




def check_article_info61(text):
    match = re.search(r"\(年/月/日\) \(年/月/日\)([\s\S]*?)PCT/ISA/210", text)
    if match:
        article_info61 = match.group(1).strip()
        return article_info61

def process_and_display_extracted_data(extracted_data):
    # Sort keys based on the first letter in descending order
    '''sorted_keys_first_letter = sorted(extracted_data.keys(), key=lambda x: x[0], reverse=True)

    # Sort keys based on the last numeric part in ascending order
    sorted_keys_last_digit = sorted(sorted_keys_first_letter,
                                    key=lambda x: int(''.join(filter(str.isdigit, x))) if any(
                                        char.isdigit() for char in x) else float('inf'))'''

    # Sort keys based on the first letter in descending order
    sorted_keys_first_letter = sorted(extracted_data.keys(), key=lambda x: x[0], reverse=True)

    # Sort keys based on the last numeric part in ascending order
    sorted_keys_last_digit_PX = sorted([key for key in sorted_keys_first_letter if key.startswith('PX')],
                                       key=lambda x: int(''.join(filter(str.isdigit, x))) if any(
                                           char.isdigit() for char in x) else float('inf'), reverse=False)
    sorted_keys_last_digit_D = sorted([key for key in sorted_keys_first_letter if key.startswith('D')],
                                      key=lambda x: int(''.join(filter(str.isdigit, x))) if any(
                                          char.isdigit() for char in x) else float('inf'), reverse=False)
    sorted_keys_last_digit_X = sorted([key for key in sorted_keys_first_letter if key.startswith('X')],
                                      key=lambda x: int(''.join(filter(str.isdigit, x))) if any(
                                          char.isdigit() for char in x) else float('inf'), reverse=False)
    sorted_keys_last_digit_Y = sorted([key for key in sorted_keys_first_letter if key.startswith('Y')],
                                      key=lambda x: int(''.join(filter(str.isdigit, x))) if any(
                                          char.isdigit() for char in x) else float('inf'), reverse=False)
    sorted_keys_last_digit_A = sorted([key for key in sorted_keys_first_letter if key.startswith('A')],
                                      key=lambda x: int(''.join(filter(str.isdigit, x))) if any(
                                          char.isdigit() for char in x) else float('inf'), reverse=False)

    sorted_keys_last_digit = sorted_keys_last_digit_PX + sorted_keys_last_digit_D + sorted_keys_last_digit_X + sorted_keys_last_digit_Y + sorted_keys_last_digit_A

    # 遍历排序后的数据并插入到文本窗口中
    compare_article = ""
    family_article  = ""
    for key in sorted_keys_last_digit:
        value = extracted_data[key]
        compare_article += f"{key}: {value['对比文件信息'][0]}\n"

    for key in sorted_keys_last_digit:
        value = extracted_data[key]
        same_family_list = value['210同族']
        formatted_result = ", ".join(same_family_list)
        family_article += f"{key}: {formatted_result}\n"

    return compare_article,family_article


def two_one_zero_iii_files(directory):
        # 关联信息获取
        related_info = related_info_files(directory)
        extracted_info = article_info_files(directory)
        figure_extractor = figure_extractor_files(directory)
        abstract_extractor = abstract_extractor_files(directory)
        # 从img_extractor中导入IMGExtractor以获取相关py内容
        extractor = IMGExtractor(directory)
        extractor.extract_data()
        extracted_data = extractor.get_extracted_data()


        for file in os.listdir(directory):
            if file.lower().endswith(".pdf") and "210" in file:
                with pdfplumber.open(os.path.join(directory, file)) as pdf:
                    pages = pdf.pages
                    text = ""
                    for page in pages:
                        text += page.extract_text()

                    #print(text)
                    # 获取article_info的信息并进行判断是否包含相应内容以判断是否正确
                    article_info41 = check_article_info41(text)
                    article_info42 = check_article_info42(text)
                    article_info43 = check_article_info43(text)
                    #print(article_info41)
                    #print(article_info42)
                    #print(article_info43)

                    # A.主题的分类
                    article_check411 = check_format41(article_info41)
                    if article_check411:
                        article_check411 = "A.主题的分类填写：正确\n\n\n"
                    else:
                        article_check411 = "A.主题的分类填写：【错误】IPC格式错误\n\n\n"

                    #B.检索领域
                    #part1 检索领域分类号是否至少覆盖主题的分类
                    article_check4211 = check_format412(article_info41)
                    article_check4212 = check_format412(article_info42)
                    # Step 1: 去重操作
                    unique_article_check4211 = set(article_check4211)
                    # Step 2: 检查去重后的元素是否都在article_check422中（即检索领域分类号是否至少覆盖主题的分类）
                    all_included = all(item in article_check4212 for item in unique_article_check4211)
                    if all_included:
                        article_check421 = True
                    else:
                        article_check421 = False
                    #part2 IPC小类格式是否正确
                    article_check422 = check_format422(article_info42)
                    #part3 关键词是否填错位置
                    article_check423 = check_article_info423(article_info42)
                    #print(article_check423)
                    #part4 是否未填写IPC、冒号或其他符号
                    if ("IPC" not in article_check423) or ("," in article_check423) or ("，" in article_check423) or ("；" in article_check423) or (";" in article_check423):
                       article_check424 = False
                    else:
                        article_check424 = True

                    if article_check421 and article_check422 and article_check423 and article_check424:
                        article_check42 = "B.检索领域\n\n检索的最低限度文献（标明分类系统和分类号）填写：正确\n\n"
                    else:
                        article_check42 = "B.检索领域\n\n检索的最低限度文献（标明分类系统和分类号）填写：【错误】\n未覆盖主题的分类/IPC小类格式错误/关键词填错位置\n\n"

                    #在国际检索时查阅的电子数据库(数据库的名称，和使用的检索词（如使用）)
                    article_check43 = ""
                    # 将article_info43转换为小写，以便不区分大小写地进行比较
                    article_info43_lower = article_info43.lower()
                    if "sipoabs" in article_info43_lower or "twabs" in article_info43_lower or "google" in article_info43_lower or "extxt" in article_info43_lower or "," in article_info43_lower or "#" in article_info43_lower:
                        article_check43 += "在国际检索时查阅的电子数据库:存在不能出现的数据库SIPOABS/TWABS/GOOGLE/EXTXT；或存在英文逗号或#，请人工核对是否存在其他问题\n\n"
                    else:
                        article_check43 += "在国际检索时查阅的电子数据库:软件未检测出问题，请人工核对是否存在其他问题\n\n"

                    #210对比文件
                    # 调用函数进行相关文件和210同族显示
                    article_check51 = "\n\nC.相关文件(210表相关文件核对检查)\n\n210表中的相关文件\n" + check_article_info51(text)
                    article_check52 = "\n\n原始信息中的相关文件\n" + process_and_display_extracted_data(extracted_data)[0]
                    #对比文件公开内容匹配
                    article_check511 = check_article_info511(directory)
                    article_check511_1 = ""
                    for match1, match2 in article_check511:
                        if match2 not in article_check51:
                            article_check511_1 += f"\n对比文件公开内容部分【错误】：\n237表【{match1}】对应的公开段落【{match2}】和210表撰写不一致\n"
                        else:
                            article_check511_1 += ""
                    #对比文件格式匹配
                    article_check512 = check_article_info512(directory)
                    article_check511_2 = ""
                    for match1, match2 in article_check512:
                        if match2 not in article_check51:
                            article_check511_2 += f"\n对比文件标题部分【错误】：\n237表【{match1}】对应的标题部分【{match2}】和210表撰写不一致\n"
                        else:
                            article_check511_2 += ""


                    #210同族
                    article_check61 = "\n\n\n关于同族专利的信息(210表同族核对检查)\n\n210表中的同族\n" + check_article_info61(
                        text)
                    article_check62 = "\n\n原始信息中的同族\n" + process_and_display_extracted_data(extracted_data)[1]


                    TWO_ONE_ZERO_iii_check = article_check411 + article_check42 + article_check43 + article_check51 + article_check52 + article_check511_1 + article_check511_2 + article_check61 + article_check62

                    return TWO_ONE_ZERO_iii_check
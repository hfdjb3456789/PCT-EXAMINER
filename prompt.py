import os
import re
import enchant.checker as checker
import chardet
import pdfplumber


def abstract_prompt_files(directory):
    for file in os.listdir(directory):
        if file.endswith(".txt") and "摘要" in file:
            file_path = os.path.join(directory, file)
            encoding = detect_encoding(file_path)
            with open(os.path.join(directory, file), 'r', encoding=encoding) as f:
                text = f.read()
                return text

def detect_encoding(file_path):
    with open(file_path, 'rb') as rawdata:
        result = chardet.detect(rawdata.read(50))  # 读取文件的前部分进行编码检测
    return result['encoding']

#检索报告电子数据库撰写prompt
def search_report_files(directory):
    # Extract information from "关联信息" PDF
    related_information = {}
    for file in os.listdir(directory):
        if file.endswith(".pdf") and "关联信息" in file:
            with pdfplumber.open(os.path.join(directory, file)) as pdf:
                page = pdf.pages[0]
                text = page.extract_text()
                related_info = extract_related_info(text)
                IPC_related_info = extract_IPC_related_info(text)
                #related_information["关联信息"] = related_info
                return  IPC_related_info,related_info

def extract_IPC_related_info(text):
    info = {}

    # 提取分类号
    pattern = r"IPC分类号：(.+?)\n"
    match = re.search(pattern, text)
    #print(match)

    if match:
        match_text = match.group(1)
        match_text = re.findall(r"[A-Z]\d{2}[A-Z]", match_text)
        #print(match_text)
        info = {"分类号": " ".join(match_text).strip()}
    return info

def extract_related_info(text):
    info = {}

    # 提取申请人
    match = re.search(r"申请[⼈人]：(.+?)代理[⼈人]/电话：", text)
    if match:
        info1 = match.group(1).strip()
        #print(info1)


    # 提取发明人
    match = re.search(r"发明[⼈人]：(.+?)代理机构名称：", text)
    if match:
        info2 = match.group(1).strip()
        #print(info2)
        # 合并申请人和发明人信息，并删除重复部分
    if info1 and info2:
        set_info1 = set(info1.split("，"))
        set_info2 = set(info2.split("，"))
        #combined_info1 = list(set_info1 & set_info2)
        #combined_info1 = [item for item in set_info1 | set_info2 if item not in set_info2 & set_info1]
        combined_info = list(set_info1 | set_info2)
        #combined_info = combined_info1 + combined_info2
        info = "，".join(combined_info)
        info = re.sub('；', '，', info)
        #print(info)
    return info

def search_report_exam(directory):
    for file in os.listdir(directory):
          if file.endswith(".pdf") and "210" in file:
              with pdfplumber.open(os.path.join(directory, file)) as pdf:
                    pages = pdf.pages
                    text = ""
                    for page in pages:
                        text += page.extract_text()

                    # 修改后摘要内容获取
                    pattern01 = r"摘要正文.+?\)([\s\S]*?)PCT/ISA/210"
                    text01 = re.search(pattern01, text)
                    text1 = None
                    if text01:
                     text1 = text01.group(1)
                     #print(text1)

                    #电子数据库内容获取
                    pattern02 = r"如使用\）\)([\s\S]*?)C\."
                    text02 = re.search(pattern02, text)
                    text2 = text02.group(1)
                    #print(text2)



                    return text1,text2

def citation_inter_exam(directory):
    for file in os.listdir(directory):
          if file.endswith(".pdf") and "237" in file:
              with pdfplumber.open(os.path.join(directory, file)) as pdf:
                    pages = pdf.pages
                    text = ""
                    for page in pages:
                        text += page.extract_text()
                    pattern01 = r"引证和解释：([\s\S]*?)新颖性"
                    text = re.search(pattern01, text)
                    text = text.group(1)

                    #print(text)
                    return text
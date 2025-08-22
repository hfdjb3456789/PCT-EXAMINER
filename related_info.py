import pdfplumber
import os
import re
import datetime


# 提取关联信息内的国际申请号、国际申请日、发明名称、分类号、优先权号、最早优先权日、申请人、发明人
# 提取请求书中的档案号、摘要一起公开的附图、申请使用的语言
# 进行最早优先权文件是否为PX文件的日期核实，对于多个优先权仅检测最早优先权日期核实，其余需人工核实

def extract_related_info(text):
    info = {}

    # 提取国际申请号
    match = re.search(r"(PCT/[A-Z]{2}\d{4}/\d{6})", text)
    if match:
        info["国际申请号"] = match.group(1).strip()

    # 提取国际申请日
    match = re.search(r"国际申请[⽇日]：(.+?)IPC分类号版本", text)
    if match:
        info["国际申请日"] = match.group(1).strip()

    # 提取发明名称
    match = re.search(r"发明名称(.+?)\n", text)
    if match:
        info["发明名称"] = match.group(1).strip()

    # 提取分类号
    match = re.search(r"IPC分类号：(.+?)\n", text)
    if match:
        info["分类号"] = match.group(1).strip()

    # 提取优先权号
    match = re.search(r"优先权号：(.+?)案件所属机构：", text)
    if match:
        priority_number = match.group(1).strip()
        info["优先权号"] = priority_number

    # 提取优先权日
    match = re.search(r"优先权[⽇日]：(.+?)国际申请[⽇日]：", text)
    if match:
        earliest_priority_date = match.group(1).strip()
        info["优先权日"] = earliest_priority_date

    # 提取最早优先权号
    match = re.search(r"优先权号：(.+?)案件所属机构：", text)
    if match:
        priority_number = match.group(1).strip()
        if "；" in priority_number:
            info["最早优先权号"] = priority_number[:priority_number.index("；")]
        else:
            info["最早优先权号"] = priority_number

    # 提取最早优先权日
    match = re.search(r"优先权[⽇日]：(.+?)国际申请[⽇日]：", text)
    if match:
        earliest_priority_date = match.group(1).strip()
        if "；" in earliest_priority_date:
            info["最早优先权日"] = earliest_priority_date[:earliest_priority_date.index("；")]
        else:
            info["最早优先权日"] = earliest_priority_date

    # 提取申请人
    match = re.search(r"申请[⼈人]：(.+?)代理[⼈人]/电话：", text)
    if match:
        applicant = match.group(1).strip()
        if "；" in applicant:
            info["申请人"] = applicant[:applicant.index("；")] + " 等"
        else:
            info["申请人"] = applicant

    # 提取发明人
    match = re.search(r"发明[⼈人]：(.+?)代理机构名称：", text)
    if match:
        info["发明人"] = match.group(1).strip()

    return info


def extract_request_information(text):
    info = {}

    # 提取申请人或代理人的档案号
    match = re.search(r"申请人或代理人的档案号(.+?)\n", text)
    if match:
        info["申请人或代理人的档案号"] = match.group(1).strip()

    # 提取应与摘要一起公布的附图图号
    match = re.search(r"应与摘要一起公布的附图图号(.+?)\n", text)
    if match:
        info["应与摘要一起公布的附图图号"] = match.group(1).strip()
    else:
        info["应与摘要一起公布的附图图号"] = ""


    # 提取国际申请所用语言
    match = re.search(r"国际申请所用语言(.+?)\n", text)
    if match:
        info["国际申请所用语言"] = match.group(1).strip()

    return info


def extract_priority_verification(text, related_info):
    priority_info = {}
    priority_number = related_info.get("优先权号")
    international_application_date = related_info.get("国际申请日")
    earliest_priority_date = related_info.get("最早优先权日")

    if not priority_number:
        priority_info["优先权日期核实"] = "优先权号为空，不存在优先权"
    elif "暂无匹配项" in text:
        priority_info["优先权日期核实"] = "优先权未公开"
    elif "CN" in text:
        # 在当前或邻近单元格内查找日期格式的内容
        #print(text)
        date_match = re.search(r'(\d{4}-\d{2}-\d{2})', text)

        if date_match:
            publication_date_str = date_match.group(1)  # Extract the matched date as a string
            publication_date = datetime.datetime.strptime(publication_date_str,
                                                          "%Y-%m-%d")  # Convert to datetime object

            international_application_date = datetime.datetime.strptime(international_application_date, "%Y-%m-%d")
            earliest_priority_date = datetime.datetime.strptime(earliest_priority_date, "%Y-%m-%d")

            if earliest_priority_date < international_application_date < publication_date:
                priority_info["优先权日期核实"] = "优先权在申请日后公开，不是PX/PY文件,请进一步优先权是否成立"
            elif publication_date < international_application_date:
                priority_info["优先权日期核实"] = "优先权在申请日前公开，请进一步核实优先权是否成立"

    #print(priority_info)
    return priority_info


def related_info_files(directory):
    # Extract information from "关联信息" PDF
    related_information = {}
    unique_priority_info = []
    for file in os.listdir(directory):
        if file.lower().endswith(".pdf") and "关联信息" in file:
            with pdfplumber.open(os.path.join(directory, file)) as pdf:
                page = pdf.pages[0]
                text = page.extract_text()
                related_info = extract_related_info(text)
                related_information["关联信息"] = related_info

    # Extract information from "请求书" PDF
    for file in os.listdir(directory):
        if file.lower().endswith(".pdf") and "请求书" in file:
            with pdfplumber.open(os.path.join(directory, file)) as pdf:
                pages = pdf.pages
                text = ""
                for page in pages:
                    text += page.extract_text()
                request_info = extract_request_information(text)
                related_information["请求书"] = request_info

    # Extract information from "优先权1" PDF
    related_information['优先权确认'] = {}
    related_priority_info = {}
    for file in os.listdir(directory):
        if file.lower().endswith(".pdf") and "优先权" in file:
            with pdfplumber.open(os.path.join(directory, file)) as pdf:
                for page in pdf.pages:
                    for table in page.extract_tables():
                        for i, row in enumerate(table):
                            for j, cell in enumerate(row):
                                if cell is not None and j > 0:  # 避免处理第一列（左边没有单元格）
                                    text = str(row[j - 1]) + str(cell)
                                    # 现在text是当前单元格与其左侧单元格内容的拼接结果
                                    #print(text)
                                    priority_info = extract_priority_verification(text, related_info)
                                    if priority_info:
                                        unique_priority_info.append(priority_info["优先权日期核实"])
                                        #print(unique_priority_info)
                                if unique_priority_info:
                                    related_priority_info = {file: unique_priority_info[0]}  # 构造带有文件名的字典
                                    related_information['优先权确认'].update(related_priority_info)  # 将带有文件名的字典合并到主字典中



    return related_information


import os
import re
import tkinter as tk
from tkinter import filedialog
import pdfplumber
from related_info import related_info_files
from article_info import article_info_files
from datetime import datetime

#表头页码是否正确及表头信息确认
def check_page_count(file_path):
    with pdfplumber.open(file_path) as pdf:
        pages = pdf.pages
        page_count = len(pages)
        text = ""
        for page in pages:
            text += page.extract_text()

        page_check = ""
        match = re.search(r"本国际检索报告总计.*(\d+).*页", text)
        if match:
            expected_page_count = int(match.group(1))
            if page_count != expected_page_count:
                page_check +=(f"\n表头自动生成的本国际检索报告页数总计【错误】，实际页码总计应为{page_count}页\n\n")
            else:
                page_check +=(f"\n表头自动生成的本国际检索报告页数总计正确\n\n")
        else :
            page_check +=(f"\n表头自动生成的本国际检索报告页数总计【错误】\n\n")
        return page_check


def check_document_info(text):
    match = re.search(r"申请人或代理人的档案号([\s\S]*?)按照条约第18条", text)
    if match:
        document_info = match.group(1).strip()
        return document_info


def two_one_zero_i_files(directory):
        # 表头关联信息获取
        related_info = related_info_files(directory)
        article_info = article_info_files(directory)
        international_application_list = related_info['关联信息']['国际申请日'].split("-")
        earliest_priority_list = related_info['关联信息']['最早优先权日'].split("-")

        for file in os.listdir(directory):
            if file.lower().endswith(".pdf") and "210" in file:
                file_path = os.path.join(directory, file)
                check_page_count(file_path)

                with pdfplumber.open(file_path) as pdf:
                    text = ""
                    for page in pdf.pages:
                        text += page.extract_text()

                    #进行申请人识别错误字替换
                    related_info['关联信息']['申请人'] = related_info['关联信息']['申请人'].replace('⼤', '大').replace('⽇', '日').replace('⼈', '人')

                    #获取document_info的信息并进行判断是否包含相应内容以判断是否正确
                    document_info = check_document_info(text)
                    #print(document_info)
                    document_check = ""

                    if ((related_info['请求书']['申请人或代理人的档案号'] and
                        related_info['关联信息']['国际申请号'] and
                        international_application_list[0] and
                        international_application_list[1] and
                        international_application_list[2] and
                        earliest_priority_list[0] and
                        earliest_priority_list[1] and
                        earliest_priority_list[2] and
                        related_info['关联信息']['申请人']) in document_info) and ("优先权" not in article_info):
                        # 执行相应的操作
                        document_check += (f"\n表头自动生成的档案号/申请号/申请日/优先权日/申请人正确\n\n")
                    elif ((related_info['请求书']['申请人或代理人的档案号'] and
                        related_info['关联信息']['国际申请号'] and
                        international_application_list[0] and
                        international_application_list[1] and
                        international_application_list[2] and
                        earliest_priority_list[0] and
                        earliest_priority_list[1] and
                        earliest_priority_list[2] and
                        related_info['关联信息']['申请人']) in document_info) and ("优先权" in article_info):
                        document_check += (f"\n表头自动生成的档案号/申请号/申请日/申请人正确,存在优先权更正文件、优先权日【错误】\n\n")
                    elif ((related_info['请求书']['申请人或代理人的档案号'] and
                        related_info['关联信息']['国际申请号'] and
                        international_application_list[0] and
                        international_application_list[1] and
                        international_application_list[2] and
                        earliest_priority_list[0] and
                        earliest_priority_list[1] and
                        earliest_priority_list[2] and
                        related_info['关联信息']['申请人']) not in document_info) and ("优先权" in article_info):
                        actual_info = f"{related_info['请求书']['申请人或代理人的档案号']}, {related_info['关联信息']['国际申请号']}, {related_info['关联信息']['国际申请日']}, {related_info['关联信息']['最早优先权日']}, {related_info['关联信息']['申请人']}"
                        document_check +=(f"\n表头自动生成的档案号/申请号/申请日/优先权日/申请人【错误】，实际应为：{actual_info}\n\n")
                    else:
                        actual_info = f"{related_info['请求书']['申请人或代理人的档案号']}, {related_info['关联信息']['国际申请号']}, {related_info['关联信息']['国际申请日']},  {related_info['关联信息']['申请人']}"
                        document_check += (
                            f"\n表头自动生成的档案号/申请号/申请日/申请人【错误】，实际应为：{actual_info};存在优先权更正文件、优先权日【错误】\n\n")

                    TWO_ONE_ZERO_check =  document_check + check_page_count(file_path)
                    return TWO_ONE_ZERO_check
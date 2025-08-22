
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

#报告的基础，表格勾选检查

def check_article_info1(text):
    match = re.search(r"报告的基础([\s\S]*?没有与摘要一起公布的附图)", text)
    if match:
        article_info1 = match.group(1).strip()
        #print(article_info1)
        return article_info1

#关于发明名称
def check_article_info11(text):
    match = re.search(r"同意申请人提出的发明名称。([\s\S]*?)发明名称由本单位确定如下：([\s\S]*?)5. 关于摘要", text)
    if match:
        article_info111 = match.group(1).strip()
        article_info112 = match.group(2).strip()
        return article_info111,article_info112

def check_article_info2(text):
    match = re.search(r"没有与摘要一起公布的附图([\s\S]*?)主题的分类", text)
    if match:
        article_info2 = match.group(1).strip()
        return article_info2
def check_article_info3(text):
    match = re.search(r"第5项\)([\s\S]*?)PCT/ISA/210", text)
    if match:
        article_info3 = match.group(1).strip()
        return article_info3

def two_one_zero_ii_files(directory):
        # 关联信息获取
        related_info = related_info_files(directory)
        extracted_info = article_info_files(directory)
        figure_extractor = figure_extractor_files(directory)
        abstract_extractor = abstract_extractor_files(directory)

        for file in os.listdir(directory):
            if file.lower().endswith(".pdf") and "210" in file:
                with pdfplumber.open(os.path.join(directory, file)) as pdf:
                    pages = pdf.pages
                    text = ""
                    for page in pages:
                        text += page.extract_text()

                    #进行申请人识别错误字替换
                    #related_info['关联信息']['申请人'] = related_info['关联信息']['申请人'].replace('⼤', '大').replace('⽇', '日').replace('⼈', '人')

                    #获取article_info的信息并进行判断是否包含相应内容以判断是否正确
                    article_info1 = check_article_info1(text)
                    article_info11 = check_article_info11(text)
                    article_info2 = check_article_info2(text)
                    article_info3 = check_article_info3(text)
                    #print(article_info1)
                    #print(article_info11)
                    #print(article_info2)
                    #print(article_info3)

                    #a.关于语言，进行国际检索基于部分填写
                    article_check1 = ""
                    if (("中文" in related_info['请求书']['国际申请所用语言']) or (
                            "英文" in related_info['请求书']['国际申请所用语言'])) and (
                    ("国际申请提交时使用的语言。\n✓" in article_info1)) and ("23.1(b))。\nb. 本国"in article_info1):
                        # 在这里写下相应的处理逻辑
                        article_check1 += ("\na.关于语言，进行国际检索基于部分填写：正确\n\n")
                    else:
                        article_check1 += (
                            "\na.关于语言，进行国际检索基于部分填写：【错误】\n\n")


                    # b.本国际检索报告考虑了本单位许可或被通知的根据细则91所做出的明显错误更正(细则43.6之二(a))。
                    article_check2 = ""
                    if ("91条" in extracted_info and "(细则43.6之二(a))。\n✓" in article_info1):
                        article_check2 += "\nb. 本国际检索报告考虑...91条...填写：正确\n\n"
                    elif ("91条" in extracted_info) and ("(细则43.6之二(a))。\n✓" not in article_info1):
                        article_check2 += "\nb. 本国际检索报告考虑...91条...填写：【错误】\n\n"
                    elif  ("91条" not in extracted_info) and ("- 106" not in extracted_info) and ("- 132" not in extracted_info) and ("(细则43.6之二(a))。\n✓" not in article_info1):
                        article_check2 += "\nb. 本国际检索报告考虑...91条...填写：正确\n\n"
                    elif ("- 106" in extracted_info or "- 132" in extracted_info) :
                        article_check2 += "\nb. 本国际检索报告考虑...91条...填写：【请核对表中指出的缺陷是否影响文本确定，若是，打电话主动细则91条更正】\n\n"
                    else:
                        article_check2 += "\nb. 本国际检索报告考虑...91条...填写：【错误】\n\n"
                    #确认210细则91条勾选
                    cetify_article_check2 = ""
                    if "(细则43.6之二(a))。\n✓" in article_info1:
                        cetify_article_check2 = True
                    if "(细则43.6之二(a))。\n✓" not in article_info1:
                        cetify_article_check2 = False

                    #c.关于国际申请中公开的任何核苷酸和/或氨基酸序列，见第I栏。
                    article_check3 = ""
                    if ("序列表" in extracted_info) and "见第I栏。\n✓" in article_info1 and "国际检索是基于下列序列表进行的" in article_info2:
                        article_check3 += "\nc.关于...核苷酸和/或氨基酸序列（见第I栏）填写：正确\n\n"
                    elif ("序列表" not in extracted_info)  and ("见第I栏。\n✓" not in article_info1) and ("国际检索是基于下列序列表进行的" not in article_info2):
                        article_check3 += "\nc.关于...核苷酸和/或氨基酸序列（见第I栏）填写：正确\n\n"
                    else:
                        article_check3 += "\nc.关于...核苷酸和/或氨基酸序列（见第I栏）填写：【错误】\n\n"
                    # 确认210序列表勾选
                    cetify_article_check3 = ""
                    if "见第I栏。\n✓" in article_info1:
                        cetify_article_check3 = True
                    if "见第I栏。\n✓" not in article_info1:
                         cetify_article_check3 = False

                    # 2. 某些权利要求被认为是不能检索的(见第II栏)。
                    article_check4 = ""
                    if "不能检索的（见第II栏）。\n✓" in article_info1 and "不能检索的意见（续第" in article_info2:
                        article_check4 += "\n2.某些权利要求被认为是不能检索的（见第II栏）填写：正确\n\n"
                    elif ("不能检索的（见第II栏）。\n✓" not in article_info1) and ("不能检索的意见（续第" not in article_info2):
                        article_check4 += "\n2.某些权利要求被认为是不能检索的（见第II栏）填写：正确\n\n"
                    else:
                        article_check4 += "\n2.某些权利要求被认为是不能检索的（见第II栏）填写：【错误】\n\n"

                    #3. 缺乏发明的单一性(见第III栏)。
                    article_check5 = ""
                    if "缺乏发明的单一性（见第III栏）。\n✓" in article_info1 and "单一性的意见（续第" in article_info2:
                        article_check5 += "\n3.缺乏发明的单一性(见第III栏)填写：正确\n\n"
                    elif ("缺乏发明的单一性（见第III栏）。\n✓" not in article_info1) and (
                            "单一性的意见（续第" not in article_info2):
                        article_check5 += "\n3.缺乏发明的单一性(见第III栏)填写：正确\n\n"
                    else:
                        article_check5 += "\n3.缺乏发明的单一性(见第III栏)填写：【错误】\n\n"

                    #4.关于发明名称
                    article_check6 = ""
                    if ("✓" in article_info11[0]) and ("✓" not in article_info11[1]):
                        article_check6 += "\n4.关于发明名称填写：正确\n\n"
                    elif  ("✓" in article_info11[0]) and ("✓" in article_info11[1]):
                        article_check6 += "\n4.关于发明名称填写：【错误】\n\n"
                    elif ("✓" in article_info11[1]) and any('\u4e00' <= char <= '\u9fff' and char not in {'\u221a', '\n'} for char in article_info11[1]):
                        article_check6 += "\n4.关于发明名称填写：正确\n\n"
                    else:
                        article_check6 += "\n4.关于发明名称填写：【错误】\n\n"

                    #5.关于摘要
                    article_check7 = ""
                    if "同意申请人提出的摘要。\n✓" in article_info1 and "申请人可以向\n✓" in article_info1:
                        article_check7 += "\n5.关于摘要填写：【错误】\n\n"
                    elif "同意申请人提出的摘要。\n✓" in article_info1 and ("申请人可以向\n✓" not in article_info1) and ("摘要正文(续" not in article_info2):
                        article_check7 += "\n5.关于摘要填写：正确\n\n"
                    elif ("同意申请人提出的摘要。\n✓" not in article_info1) and ("申请人可以向\n✓" in article_info1) and ("摘要正文(续" in article_info2):
                        article_check7 += "\n5.关于摘要填写：正确\n\n"
                    else:
                        article_check7 += "\n5.关于摘要填写：【错误】\n\n"

                    #6.关于附图
                    article_check8 = ""
                    figure_request = ""
                    figure_figure_extractor = ""
                    figure_desc_extractor = ""
                    figure_request = "应与摘要一起公布的附图图号: " + str(related_info["请求书"]['应与摘要一起公布的附图图号'])
                    if isinstance(figure_extractor[0], list):
                        figure_figure_extractor = ", ".join(figure_extractor[0])
                    else:
                        figure_figure_extractor = figure_extractor[0]
                    if isinstance(figure_extractor[1], list):
                        figure_desc_extractor = ", ".join(figure_extractor[1])
                    else:
                        figure_desc_extractor = figure_extractor[1]
                    article_check8 = "\n6.关于附图（请基于请求书、说明书、附图中的图号进行人工核对）\n\n请求书" + figure_request + "\n\n附图中的图号： " + figure_figure_extractor + "\n\n说明书中的图号： " + figure_desc_extractor + "\n"

                    #第I栏 核苷酸和/或氨基酸序列
                    article_check31 = ""
                    if "国际检索是基于下列序列表进行的" in article_info2:
                        article_check31 += "\n第I栏 核苷酸和/或氨基酸序列：（请人工核实填写内容）\n\n"
                    else:
                        article_check31 += ""

                    # 第II栏 某些权利要求被认为是不能检索的意见
                    article_check41 = ""
                    if "不能检索的意见（续第"  in article_info2:
                        article_check41 += "\n第II栏 某些权利要求被认为是不能检索的意见：（请人工核实填写内容）\n\n"
                    else:
                        article_check41 += ""

                    # 第III栏 缺乏发明单一性的的意见
                    article_check51 = ""
                    if "单一性的意见（续第"  in article_info2:
                        article_check51 += "\n第III栏 缺乏发明单一性的的意见：（请人工核实填写内容）\n\n"
                    else:
                        article_check51 += ""



                    #第IV栏 摘要正文
                    if article_info3:
                       abstract_modify_text = article_info3
                       # 在文本中查找并将“所述”、“本申请”、“实施例”、“它”的出现标红
                       abstract_modify_text = re.sub(r"(所述|本申请|实施例|它|本发明|该公开)", r"【\g<0>】", abstract_modify_text)
                       # 在文本中查找并将连续的中文字符标红
                       pattern1 = re.compile(r'([\u4e00-\u9fa5]+)\1+?')  # 匹配中文字符的连续重复
                       abstract_modify_text = re.sub(pattern1, r'【\g<0>】', abstract_modify_text)

                       # 在文本中查找并将未以句号结尾的中文字符标红
                       pattern2 = re.compile(r'([\u4e00-\u9fa5])(?<!。|\.)$')  # 匹配未以句号结尾的中文字符
                       abstract_modify_text = re.sub(pattern2, r'【\g<0>】', abstract_modify_text)
                       abstract_technical_word = abstract_extractor[1]
                       formatted_result = ", ".join(abstract_technical_word)
                       article_check9 = "\n\n第IV栏 摘要正文\n摘要问题（重复字词、结尾未加句号、所述|本申请|实施例|它|本发明|该公开）：\n" + abstract_modify_text + "\n\n摘要修改参考技术术语(请注意是否存在说明书撰写所带来的同一技术术语存在不同附图标记问题（填写前在参考技术术语中使用“Ctrl+f”查找）)：\n" + formatted_result
                    else:
                        article_check9 = ""



                    TWO_ONE_ZERO_ii_check = article_check1 + article_check2 + article_check3  + article_check4 + article_check5 + article_check6 + article_check7 + article_check8 + article_check31 + article_check41 + article_check51 + article_check9
                    return TWO_ONE_ZERO_ii_check,cetify_article_check2,cetify_article_check3
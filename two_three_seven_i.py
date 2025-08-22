import os
import re
import tkinter as tk
from tkinter import filedialog
import pdfplumber
from related_info import related_info_files
from article_info import article_info_files
from two_one_zero_ii import two_one_zero_ii_files
import datetime
from claims_cite import claims_cite_files
from claims_cite_other1 import claims_cite_other1_files


#表头信息核对
def check_document_info(text):
    #表头著录项目信息获取
    match = re.search(r"申请人或代理人的档案号([\s\S]*?)本意见包括关于下列各项标明的内容", text)
    if match:
        document_info = match.group(1).strip()
        return document_info

def check_document_info2(text):
    #表头著录项目信息获取
    match = re.search(r"本意见包括关于下列各项标明的内容：([\s\S]*?)$", text)
    if match:
        document_info2 = match.group(1).strip()
        return document_info2

def check_document_info3(text):
    #表头著录项目信息获取
    match = re.search(r"引证和解释：([\s\S]*?)\n(新颖性\n[\s\S]*?)$", text)
    if match:
        document_info3 = match.group(2).strip()
        return document_info3




def two_three_seven_i_files(directory):
    # 表头关联信息获取
    related_info = related_info_files(directory)
    article_info = article_info_files(directory)
    #进行国际申请日格式转换为列表不含首字符为0的字符串，如2022-12-04，结果为['2022', '12', '4']
    international_application_list = related_info['关联信息']['国际申请日'].split("-")
    for i in range(len(international_application_list)):
        if international_application_list[i][0] == "0":
            international_application_list[i] = international_application_list[i][1:]

    # 进行最早优先权日格式转换为列表不含首字符为0的字符串，如2022-12-04，结果为['2022', '12', '4']
    if related_info['关联信息']['最早优先权日']:
        earliest_priority_list = related_info['关联信息']['最早优先权日'].split("-")

        for i in range(len(earliest_priority_list)):
            if earliest_priority_list[i][0] == "0":
                earliest_priority_list[i] = earliest_priority_list[i][1:]
    else:
        # 如果优先权日为空，则不进行处理
        earliest_priority_list = []
    #分类号基于分号转换为列表
    #有空格分类号，如G01N 1/28
    related_info_classification1= related_info['关联信息']['分类号'].split("；")
    #无空格分类号，如G01N1/28
    related_info_classification2 = [classification.replace(' ', '') for classification in related_info['关联信息']['分类号'].split("；")]


    text1_class = None
    for file in os.listdir(directory):
          #获取210表中的主题的分类
          if file.lower().endswith(".pdf") and "210" in file:
              with pdfplumber.open(os.path.join(directory, file)) as pdf:
                    pages = pdf.pages
                    text1 = ""
                    for page in pages:
                        text1 += page.extract_text()
                    pattern1_class = r"主题的分类([\s\S]*?)按照国际专利分类"                   
                    text1_class_match = re.search(pattern1_class, text1)
                    if text1_class_match:
                       text1_class = text1_class_match.group(1).strip().replace('\n', '')
                       print(text1_class)


          if file.lower().endswith(".pdf") and "237" in file:
              with pdfplumber.open(os.path.join(directory, file)) as pdf:
                    pages = pdf.pages
                    text = ""
                    for page in pages:
                        text += page.extract_text()

                    #获取237表中主题的分类
                    pattern2_class = r"国家分类及IPC([\s\S]*?)申请人"
                    text2_class_match = re.search(pattern2_class, text)
                    text2_class = text2_class_match.group(1).strip().replace('\n', '')

                    # 进行申请人识别错误字替换
                    related_info['关联信息']['申请人'] = related_info['关联信息']['申请人'].replace('⼤', '大').replace(
                        '⽇', '日').replace('⼈', '人')

                    # 获取article_info的信息并进行判断是否包含相应内容以判断是否正确
                    document_info = check_document_info(text)

                    #print(document_info)
                    #print(related_info['关联信息']['申请人'])
                    document_check1 = ""
                    document_check11 = ""
                    document_check12 = ""
                    document_check13 = ""

                    #档案号/申请号/申请日/申请人判断
                    if (related_info['请求书']['申请人或代理人的档案号'] and
                         related_info['关联信息']['国际申请号'] and
                         all(international_application_list) and
                         related_info['关联信息']['申请人']) in document_info :
                        # 执行相应的操作
                        document_check11 += (f"\n表头自动生成的档案号/申请号/申请日/申请人正确；")
                    else:
                        actual_info11 = f"{related_info['请求书']['申请人或代理人的档案号']}, {related_info['关联信息']['国际申请号']}, {related_info['关联信息']['国际申请日']}, {related_info['关联信息']['申请人']}"
                        document_check11 += (
                            f"\n表头自动生成的档案号/申请号/申请日/申请人【错误】，实际应为：{actual_info11}；")

                    #优先权日判断
                    if earliest_priority_list:
                        if all(item in document_info for item in earliest_priority_list) and (
                                "优先权" not in article_info):
                            document_check12 += (f"表头自动生成的优先权日正确；")
                        else:
                            document_check12 += (
                                f"表头自动生成的优先权日【错误】，实际应为：{earliest_priority_list}/或存在优先权更正文件导致日期变更"
                            )
                    else:
                        document_check12 += (f"表头自动生成的优先权日正确；")

                    # 分类号判断
                    if (all(item in document_info for item in related_info_classification1) or all(item in document_info for item in related_info_classification2)) and text2_class == text1_class:
                        # 执行相应的操作
                        document_check13 += (f"表头自动生成的分类号正确。\n\n")
                    else:
                         document_check13 += (
                        f"表头自动生成的分类号【错误】，实际应为：案件信息中IPC{related_info_classification1}/或210中主题的分类：{text1_class}。\n\n")
                    document_check1 = "表头信息：" + document_check11 + document_check12 + document_check13

                    #本意见包括关于下列各项标明的内容：
                    document_info2 = check_document_info2(text)
                    #print(document_info2)
                    document_check21 = ""
                    document_check211 = ""
                    document_check212 = ""
                    document_check213 = ""
                    document_check214 = ""
                    document_check215 = ""
                    document_check216 = ""
                    document_check217 = ""
                    document_check218 = ""
                    # 第I栏 意见的基础
                    if ("意见的基础\n✓" in document_info2) and ("国际申请提交时使用的语言。\n✓" in document_info2):
                        document_check211 = "\n1.本意见包括关于下列各项标明的内容：\n第I栏 意见的基础勾选：正确"
                    else:
                        document_check211 = "\n1.本意见包括关于下列各项标明的内容：\n第I栏 意见的基础勾选：【错误】"
                    # 第II栏 优先权
                    if ("优先权\n✓" in document_info2) and ("没有要求优先权的情况下做出的" in document_info2):
                        document_check212 = "\n第II栏 优先权勾选：正确（例外：如果没有P O E类文件，该✓及补充意见不需填写）\n"
                    elif ("优先权\n✓" not in document_info2) and ("没有要求优先权的情况下做出的" not in document_info2):
                        document_check212 = "\n第II栏 优先权勾选：正确\n"
                    else:
                        document_check212 = "\n第II栏 优先权勾选：【错误】\n"
                    #第III栏 不做出关于新颖性、创造性和工业实用性的意见
                    if ("工业实用性的意见\n✓" in document_info2) and ("以致不能形成有意义的意见" in document_info2):
                        document_check213 = "第III栏 不做出关于新颖性、创造性和工业实用性的意见勾选：正确\n"
                    elif ("工业实用性的意见\n✓" not in document_info2) and ("以致不能形成有意义的意见" not in document_info2):
                        document_check213 = "第III栏 不做出关于新颖性、创造性和工业实用性的意见勾选：正确\n"
                    else:
                        document_check213 = "第III栏 不做出关于新颖性、创造性和工业实用性的意见勾选：【错误】\n"
                    # 第IV栏 缺乏发明的单一性
                    if ("缺乏发明的单一性\n✓" in document_info2) and ("没有满足发明的单一性要求" in document_info2):
                        document_check214 = "第IV栏 缺乏发明的单一性勾选：正确\n"
                    elif ("缺乏发明的单一性\n✓" not in document_info2) and ("没有满足发明的单一性要求" not in document_info2):
                        document_check214 = "第IV栏 缺乏发明的单一性勾选：正确\n"
                    else:
                        document_check214 = "IV栏 缺乏发明的单一性勾选：【错误】\n"
                    # 第V栏 按照细则43之二.1(a)(i)关于新颖性、创造性或工业实用性的推断性声明；支持这种声明的引证和解释
                    if ("支持这种声明的引证和解释\n✓" in document_info2) and ("创造性（IS）" in document_info2):
                        document_check215 = "第V栏 ...关于新颖性、创造性或工业实用性...引证和解释勾选：正确\n"
                    elif ("缺乏发明的单一性\n✓" not in document_info2) and ("没有满足发明的单一性要求" not in document_info2):
                        document_check215 = "第V栏 ...关于新颖性、创造性或工业实用性...引证和解释勾选：正确\n"
                    else:
                        document_check215 = "第V栏 ...关于新颖性、创造性或工业实用性...引证和解释勾选：【错误】\n"
                    # 第VI栏 某些引用的文件
                    if ("某些引用的文件\n✓" in document_info2) and ("非书面公开的种类" in document_info2):
                        document_check216 = "第VI栏 某些引用的文件勾选：正确\n"
                    elif ("某些引用的文件\n✓" not in document_info2) and ("非书面公开的种类" not in document_info2):
                        document_check216 = "第VI栏 某些引用的文件勾选：正确\n"
                    else:
                        document_check216 = "第VI栏 某些引用的文件勾选：【错误】\n"
                    # 第VII栏 国际申请中的某些缺陷
                    if ("国际申请中的某些缺陷\n✓" in document_info2) and ("下列形式或内容缺陷" in document_info2):
                        document_check217 = "第VII栏 国际申请中的某些缺陷勾选：正确\n"
                    elif ("国际申请中的某些缺陷\n✓" not in document_info2) and ("下列形式或内容缺陷" not in document_info2):
                        document_check217 = "第VII栏 国际申请中的某些缺陷勾选：正确\n"
                    else:
                        document_check217 = "第VII栏 国际申请中的某些缺陷勾选：【错误】\n"
                    # 第VIII栏 对国际申请的某些意见
                    if ("对国际申请的某些意见\n✓" in document_info2) and (
                                "权利要求是否得到说明书的充分支持" in document_info2):
                        document_check218 = "第VIII栏 对国际申请的某些意见勾选：正确\n\n\n"
                    elif ("对国际申请的某些意见\n✓" not in document_info2) and (
                                "权利要求是否得到说明书的充分支持" not in document_info2):
                        document_check218 = "第VIII栏 对国际申请的某些意见勾选：正确\n\n\n"
                    else:
                        document_check218 = "第VIII栏 对国际申请的某些意见勾选：【错误】\n\n\n"

                    document_check21 = document_check211 + document_check212 + document_check213 + document_check214 + document_check215 + document_check216 + document_check217 + document_check218

                    #第I栏 意见的基础（详细）
                    document_check31 = ""
                    document_check311 = ""
                    document_check312 = ""
                    # 1.关于语言，本意见的制定基于：
                    if ("国际申请提交时使用的语言。\n✓" in document_info2) :
                        document_check311 = "第I栏 意见的基础（详细）\n1.关于语言，本意见的制定基于勾选：正确\n"
                    else:
                        document_check311 = "第I栏 意见的基础（详细）\n1.关于语言，本意见的制定基于勾选：【错误】\n"
                    #91条表格勾选210、237联合
                    cetify_article_check2 = two_one_zero_ii_files(directory)[1]
                    if cetify_article_check2==True and "（细则 43之二1（b））。\n✓" in document_info2:
                        match = re.search(r"补充意见：([\s\S]*?)PCT/ISA/237", text)
                        if "明显错误更正页的基础上" in match.group(1) :
                           document_check312 = "2.根据细则91所做出的明显错误更正勾选：正确\n"
                        else:
                           document_check312 = "2.根据细则91所做出的明显错误更正勾选：【错误】未填写补充意见或补充意见格式不正确\n"
                    elif cetify_article_check2==False and ("（细则 43之二1（b））。\n✓" not in document_info2):
                        document_check312 = "2.根据细则91所做出的明显错误更正勾选：正确\n"
                    else:
                        document_check312 = "2.根据细则91所做出的明显错误更正勾选：【错误】\n"
                    #序列表勾选210、237联合
                    cetify_article_check3 = two_one_zero_ii_files(directory)[2]
                    if cetify_article_check3==True :
                           document_check313 = "3/4.序列表勾选：需勾选涉及序列表第3项或第4项，需人工核查是否勾选正确）\n\n"
                    elif cetify_article_check3==False and ("基于下列序列表做出的：\n✓" not in document_info2):
                        document_check313 = "3/4.序列表勾选：正确\n\n"
                    else:
                        document_check313 = "3/4.序列表勾选：需勾选涉及序列表第3项或第4项，请人工核查是否勾选正确）\n\n"

                    document_check31 = document_check311 + document_check312 + document_check313

                    #第II栏 优先权
                    document_check41 = "\n第II栏 优先权（请人工进行核对）\n"
                    # 获取关联信息、请求书、优先权1文件py内容
                    related_info_priority = related_info_files(directory)['优先权确认']
                    for key, value in related_info_priority.items():
                        document_check41 += f"{key}: {value}\n"
                    #print(document_check41)

                    #第III栏 不做出关于新颖性、创造性和工业实用性的意见
                    document_check42 = ""
                    if ("以致不能形成有意义的意见" in document_info2):
                        document_check42 += "第III栏 不做出关于新颖性、创造性和工业实用性的意见(请人工核对填写是否正确)"
                    else:
                        pass

                    #第IV栏 缺乏发明的单一性
                    document_check43 = ""
                    if ("没有满足发明的单一性要求" in document_info2):
                        document_check43 += "第IV栏 缺乏发明的单一性(请人工核对填写是否正确)"
                    else:
                        pass

                    #第V栏 按照细则43之二.1(a)(i)关于新颖性、创造性或工业实用性的推断性声明；支持这种声明的引证和解释
                    document_info3 = check_document_info3(text)  #新颖性评述之后的文本
                    #print(document_info3)

                    document_check44 = "\n\n第V栏 按细则43之二.1（a）（i）关于新颖性、创造性或工业实用性的推测性声明"
                    # 237引证和解释检查
                    document_check441 = "\n\n（一）声明：（请进行人工核查）\n\n"
                    marked_text_technical = "（二）.237引证与解释：（重复字词、所述|英文逗号|中文空格|英文空格）（请继续进行人工核查）\n" + \
                                                extract_strings(text)[0] + '\n\n'
                    if extract_strings(text)[1]:
                       technical_info_check1 = "（a).同一附图标记可能的不同技术术语问题（若存在单个字的技术术语请人工确认）：" + f"【{extract_strings(text)[1]}】" + '\n'
                    else:
                        technical_info_check1 = "（a).同一附图标记可能的不同技术术语问题（若存在单个字的技术术语请人工确认）：\n"
                    if extract_strings(text)[2]:
                        technical_info_check2 = "（b).重复出现的附图标记（人工确认该附图标记问题，Ctrl+F）：" + f"【{extract_strings(text)[2]}】" + '\n'
                    else:
                        technical_info_check2 = "（b).重复出现的附图标记（人工确认该附图标记问题，Ctrl+F）：\n"


                    #第VIII栏的合理预期
                    document_check4421 = ""
                    if ("合理预期" in document_info3) and ("合理预期" not in extract_strings(text)[0]):
                        document_check4421 += "【未说明声明和解释是基于合理预期】"
                    else:
                        pass

                    # 新颖性、创造性、实用性评述部分
                    document_check443 = "\n\n（三）.新颖性、创造性、实用性评述部分：(请进行人工核查)\n\n"
                    if "PCT条约33（3）规定的实用性" in document_info3:
                        document_check443 += "【结论部分撰写有误】"
                    else:
                        pass


                    #所有document_check44合并
                    if ("创造性（IS）" in document_info2):
                        document_check44 += document_check441 + marked_text_technical + technical_info_check1 + technical_info_check2 + document_check4421 + document_check443
                    else:
                        pass

                    #第VI栏 某些引用的文件
                    document_check45 = ""
                    if ("非书面公开的种类" in document_info2):
                        document_check45 += "第VI栏 某些引用的文件(请人工核对填写是否正确)"
                    else:
                        pass




                    #第VII栏 国际申请中的某些缺陷
                    document_check46 = "\n\n第VII栏 国际申请中的某些缺陷（原始信息提取的第VII栏引用问题核对检查,请进一步结合系统自带检查和Finder）\n"
                    # 获取权利要求引用问题的py文件
                    claims_cite = claims_cite_files(directory)
                    for cite in claims_cite:
                        document_check46 += cite + "\n"


                    #第VIII栏 对国际申请的某些意见
                    document_check47 = "\n\n第VIII栏 对国际申请的某些意见\n(原始信息提取的第VIII项引用问题核对检查，其他第VIII项问题检查请使用系统自带检查和Finder;若第VIII栏合理预期与摘要内容相关，请注意修改摘要)\n"
                    # 获取权利要求其他引用问题的py文件
                    claims_cite_other1 = claims_cite_other1_files(directory)
                    for cite_other1 in claims_cite_other1:
                        document_check47 += cite_other1+ "\n"

                    document_check2 = document_check21 + document_check31 + document_check41 + document_check42 + document_check43 + document_check44 + document_check45 + document_check46 + document_check47
                    TWO_ONE_ZERO_check = document_check1 + document_check2
                    #print(TWO_ONE_ZERO_check)
                    return TWO_ONE_ZERO_check

def extract_strings(text):
   pattern01 = r"引证和解释：([\s\S]*?)新颖性"
   text1 = re.search(pattern01, text)
   if text1:
    # 标红所述，英文逗号，中文空格，英文空格
    modified_text = re.sub(r"(所述|,|\x20|\u3000)", r"【\g<0>】", text1.group(1))

    # 在文本中查找并将连续的中文字符标红
    pattern2 = re.compile(r'([\u4e00-\u9fa5]+)\1+?')  # 匹配中文字符的连续重复
    modified_text = re.sub(pattern2, r'【\g<0>】', modified_text)

    # 处理技术术语相同但附图标记不同、或者技术术语不同但附图标记相同的情况
    # 移除换行符
    #text1_1 = re.sub(r'\n', '', text1.group(1))
    #print(text1_1)
    # 匹配第一部分内容
    pattern1_1 = r"((D\d+.+[(（][\s\S]*?\。)\n)(|D\d+)"
    matched_strings1_1 = re.findall(pattern1_1, text1.group(1))
    #print(matched_strings1_1)
    matched_strings_modified = set()
    if matched_strings1_1:
       for match in matched_strings1_1:
        match1_1 = re.sub(r'\n', '', match[0])
        pattern02 = r"([\u4e00-\u9fa5]{2})(\d+[a-zA-Z]|\d+|[\u005B\uFF08\u0028]\d+[\uFF09\u0029\u005D]|[\u005B\uFF08\u0028]\d+[a-zA-Z][\uFF09\u0029\u005D])"
        matched_strings_original = re.findall(pattern02, match1_1)

        if matched_strings_original:
           for i in range(len(matched_strings_original)):
            for j in range(i + 1, len(matched_strings_original)):
                condition1 = matched_strings_original[i][0] == matched_strings_original[j][0] and matched_strings_original[i][1] != matched_strings_original[j][1]
                condition2 = matched_strings_original[i][1] == matched_strings_original[j][1] and matched_strings_original[i][0] != matched_strings_original[j][0]
                if condition1 or condition2:
                    matched_strings_modified.add(matched_strings_original[i])
                    matched_strings_modified.add(matched_strings_original[j])

    matched_strings_modified1 = ', '.join(['{}{}'.format(pair[0], pair[1]) for pair in matched_strings_modified if ('图' not in pair[0] and '明书' not in pair[0] and '书第' not in pair[0] and '要求' not in pair[0])])

    # 获取重复的附图标记
    pattern02 = r"([\u4e00-\u9fa5]{2})(\d+[a-zA-Z]|\d+|[\u005B\uFF08\u0028]\d+[\uFF09\u0029\u005D]|[\u005B\uFF08\u0028]\d+[a-zA-Z][\uFF09\u0029\u005D])"
    matched_strings_original2 = re.findall(pattern02, text1.group(1))
    group_2_list = [item[1] for item in matched_strings_original2 if ('图' not in item[0]
                 and '明书' not in item[0]
                 and '书第' not in item[0]
                 and '要求' not in item[0])]
    duplicates = [item for item in group_2_list if group_2_list.count(item) > 1]
    unique_duplicates = list(set(duplicates))
    unique_duplicates = [item for item in unique_duplicates if item not in [match[1] for match in matched_strings_modified]]
    unique_duplicates = '，'.join(unique_duplicates)

    #print(modified_text)
    return modified_text, matched_strings_modified1, unique_duplicates
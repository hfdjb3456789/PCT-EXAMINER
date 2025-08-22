import os
import re
import enchant.checker as checker
import chardet


def abstract_extractor_files(directory):
    for file in os.listdir(directory):
        if file.lower().endswith(".txt") and "摘要" in file:
            file_path = os.path.join(directory, file)
            encoding = detect_encoding(file_path)
            with open(os.path.join(directory, file), 'r', encoding=encoding,errors='ignore') as f:
                text = f.read()
            marked_text = mark_red(text)
            #print(marked_text)
            # 摘要中进行技术术语替换和提示
            matched_abstract_cut = re.findall(r"([\u4e00-\u9fa5])", text)
            matched_abstract_cut = list(set(matched_abstract_cut))

            for file in os.listdir(directory):
                if file.lower().endswith(".txt") and "说明书" in file:
                    file_path = os.path.join(directory, file)
                    encoding = detect_encoding(file_path)
                    with open(os.path.join(directory, file), 'r', encoding=encoding,errors='ignore') as f:
                        text2 = f.read()
                    if "图" in text2:
                     matched_strings_all2 = extract_strings(text2)
                     matched_abstract_single = []
                     matched_abstract_compare = []

                     for char in matched_abstract_cut:
                        for string in matched_strings_all2:
                            pattern = r".+?(.)(\d+[a-zA-Z]|\d+|[\u005B\uFF08\u0028]\d+[\uFF09\u0029\u005D]|[\u005B\uFF08\u0028]\d+[a-zA-Z][\uFF09\u0029\u005D])"
                            string_last = re.match(pattern, string)
                            if string_last and char == string_last.group(1):
                                matched_abstract_single.append(char)
                                matched_abstract_compare.append(string)
                    # print(matched_abstract_compare)

                    # 去除存在包含关系的技术术语，仅保留对应的最短技术术语
                     pattern = r"(.+?)(\d+[a-zA-Z]|\d+|[\u005B\uFF08\u0028]\d+[\uFF09\u0029\u005D]|[\u005B\uFF08\u0028]\d+[a-zA-Z][\uFF09\u0029\u005D])"
                     result = {}

                     for string in matched_abstract_compare:
                        match = re.match(pattern, string)
                        if match:
                            group1 = match.group(1)
                            group2 = match.group(2)
                            if group2 in result:
                                if len(group1) < len(result[group2]):
                                    result[group2] = group1
                            else:
                                result[group2] = group1

                     result_list = []
                     for key in sorted(result.keys()):
                        result_list.append(result[key]  + key )
                     # print("[" + ", ".join(result_list) + "]")
                    else:
                     result_list = []
    return marked_text, result_list


def detect_encoding(file_path):
    with open(file_path, 'rb') as rawdata:
        result = chardet.detect(rawdata.read(50))  # 读取文件的前部分进行编码检测
    return result['encoding']


def mark_red(text):
    # 在文本中查找并将“所述”、“本申请”、“实施例”、“它”的出现标红
    text = re.sub(r"(所述|本申请|实施例|它|本发明|该公开)", r"【\g<0>】", text)

    # 在文本中查找并将拼写错误的英文单词标红
    '''spell_checker = checker.SpellChecker("en_US")
    words = re.findall(r"[a-zA-Z]+", text)
    for word in words:
        if not spell_checker.check(word):
            text = text.replace(word, "【{}】".0format(word))'''

    # 在文本中查找并将连续的中文字符标红
    pattern1 = re.compile(r'([\u4e00-\u9fa5]+)\1+?')  # 匹配中文字符的连续重复
    text = re.sub(pattern1, r'【\g<0>】', text)

    # 在文本中查找并将未以句号结尾的中文字符标红
    pattern2 = re.compile(r'([\u4e00-\u9fa5])(?<!。|\.)$')  # 匹配未以句号结尾的中文字符
    text = re.sub(pattern2, r'【\g<0>】', text)


    return text


def extract_strings(text):
    # 获取多个中文字符+数字的格式
    pattern02 = r"([\u4e00-\u9fa5]+)(\d+[a-zA-Z]|\d+|[\u005B\uFF08\u0028]\d+[\uFF09\u0029\u005D]|[\u005B\uFF08\u0028]\d+[a-zA-Z][\uFF09\u0029\u005D])"
    matched_strings_original = re.findall(pattern02, text)
    #print(matched_strings_original)
    matched_strings_modified = []
    for s in matched_strings_original:
        if "\u005B" not in s[1] and "\uFF08" not in s[1] and "\u0028" not in s[1]:
            matched_strings_modified.append((s[0], f"（{s[1]}）"))
        else:
            matched_strings_modified.append((s[0], s[1]))
    matched_strings = []
    for string in matched_strings_modified:
        if "图" not in string[0]:
            matched_strings.append(string)
    #print(matched_strings)

    matched_strings1 = []
    matched_strings2 = []

    # 将matched_strings1包含所述;matched_strings2不包含所述
    for string in matched_strings:
        if "所述" in string[0]:
            matched_strings1.append(string[0] + string[1])
        else:
            matched_strings2.append(string[0] + string[1])
    #print(matched_strings1)
    #print(matched_strings2)

    # matched_strings1以"所述"为分隔符，取分隔后的第二部分
    matched_strings1 = [string.split("所述")[1].strip() for string in matched_strings1]
    # 代码将matched_strings1中的重复元素去除，得到一个去重后的列表matched_strings11
    matched_strings11 = list(set(matched_strings1))
    # 只保留不包含matched_strings1中任何子字符串的字符串，将筛选后的字符串列表赋值给matched_strings21
    matched_strings21 = [string for string in matched_strings2 if
                         not any(substring in string for substring in matched_strings1)]
    # 代码将matched_strings2中的重复元素去除，得到一个去重后的列表matched_strings21
    matched_strings21 = list(set(matched_strings21))
    #print(matched_strings21)

    # 获取所有合适的带附图标记的技术术语
    matched_strings_all = matched_strings11 + matched_strings21
    #print(matched_strings_all)

    return matched_strings_all

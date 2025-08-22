import os
import re
import chardet


def detect_encoding(file_path):
    with open(file_path, 'rb') as rawdata:
        result = chardet.detect(rawdata.read(50))  # 读取文件的前部分进行编码检测
    return result['encoding']


def claims_cite_other1_files(directory):
    for file in os.listdir(directory):
        if file.lower().endswith(".txt") and "权利要求" in file:
            file_path = os.path.join(directory, file)
            encoding = detect_encoding(file_path)
            with open(os.path.join(directory, file), 'r', encoding=encoding, errors='ignore') as f:
                text = f.read()

                # 第一次匹配,匹配格式如“6.权利要求6”、“6.权利要求7”、“6.权利要求4-6”、“6.权利要求4-7”
                first_pattern1 = r"(\d+)..+?[\u4e00-\u9fa5]{2}(\d+)([\u4e00-\u9fa5]{3}.+?)，"
                first_matches1 = re.findall(first_pattern1, text)
                first_pattern2 = r"(\d+)..+?\d+[\u4e00-\u9fa5-——、~](\d+)([\u4e00-\u9fa5]{3}.+?)，"
                first_matches2 = re.findall(first_pattern2, text)
                # print(first_matches)

                claims_cite_other11 = []
                claims_cite_other12 = []
                claims_cite_other1 = []

                for match in first_matches1:
                    group1, group2, group3 = match[0], match[1], match[2]

                    # 条件判断
                    condition1 = int(group2) >= int(group1)
                    condition2 = all('\u4e00' <= char <= '\u9fff' for char in group3) and any(
                            keyword in group3 for keyword in ["任一", "任意", "之一"])
                    if condition1 and not condition2:
                        # print(f"权利要求{group1}对自身或在后权利要求进行了引用")
                        claims_cite_other11.append(f"权利要求{group1}对自身或在后权利要求进行了引用")
                        #print(claims_cite_other1)

                    if condition1 and condition2:
                        # print(f"权利要求{group1}对于单一在先权利要求使用了择一引用方式")
                        claims_cite_other11.append(f"权利要求{group1}对自身或在后权利要求进行了择一引用方式")
                        #print(claims_cite_other1)


                    if condition2 and not condition1:
                        # print(f"权利要求{group1}对于单一在先权利要求使用了择一引用方式")
                        claims_cite_other11.append(f"权利要求{group1}对于单一在先权利要求使用了择一引用方式")
                        #print(claims_cite_other1)


                for match in first_matches2:
                    group1, group2, group3 = match[0], match[1], match[2]

                    # 条件判断
                    condition1 = int(group2) >= int(group1)

                    if condition1:
                        # print(f"权利要求{group1}对自身或在后权利要求进行了引用")
                        claims_cite_other12.append(f"权利要求{group1}对自身或在后权利要求进行了引用")
                        #print(claims_cite_other12)

                    claims_cite_other1 = claims_cite_other11 + claims_cite_other12
                    claims_cite_other1 = sorted(claims_cite_other1)



                return claims_cite_other1

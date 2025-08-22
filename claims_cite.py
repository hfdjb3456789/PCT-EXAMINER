import os
import re
import chardet

def detect_encoding(file_path):
    with open(file_path, 'rb') as rawdata:
        result = chardet.detect(rawdata.read(1024))
    return result['encoding']

def process_file(file_path):
    with open(file_path, 'r', encoding=detect_encoding(file_path)) as f:
        text = f.read()

        # 提取权利要求的正则表达式
        pattern = r"(\d+.).+?(权利要求[\d]+[\d或、至和\-—~]+[\d]+.+?)([\u4e00-\u9fff]{2})，"
        matches = re.findall(pattern, text)

        previous_numbers_types = []
        invalid_claims = []

        for match in matches:
            original_number = match[1]
            updated_number = re.sub(r'(\d+)[-—~至](\d+)', lambda m: '、'.join(
                str(i) for i in range(int(m.group(1)), int(m.group(2)) + 1)), original_number)
            current_number = int(re.search(r'\d+', match[0]).group())

            current_type = match[2]
            previous_type = current_type[-1] if current_type else None

            invalid_references1 = []
            invalid_references2 = []

            # 检查多项从属权利要求的引用情况
            invalid_case1 = re.findall(r'(\d+或\d+|\d+或\d+或\d+|\d+或\d+或\d+或\d+|\d+或\d+或\d+或\d+或\d+)',
                                       match[1])
            invalid_case2 = re.findall(r'(\d+或\d+、\d+|\d+、\d+或\d+)', match[1])
            invalid_case3 = re.findall(r'(任一|任意一|之一)', match[1])
            invalid_case4 = re.findall(
                r'(\d+或\d+和\d+|\d+和\d+或\d+)', match[1])
            if invalid_case4 or not (invalid_case1 or invalid_case2 or invalid_case3):
                invalid_references1.append(match[0][:-1])

            for (previous_number, previous_type) in previous_numbers_types:
                if str(previous_number) in updated_number and str(previous_type) == current_type:
                    invalid_references2.append(str(previous_number))

            invalid_claim1 = ""
            invalid_claim2 = ""

            if invalid_references1:
                invalid_claim1 += f"权利要求{match[0][:-1]}为多项从属权利要求，其未择一引用在前的权利要求，因此不符合PCT实施细则6.4（a）的规定。"

            if invalid_references2:
                invalid_claim2 += f"权利要求{match[0][:-1]}为多项从属权利要求，其引用了在前的多项从属权利要求，因此不符合PCT实施细则6.4（a）的规定。"

            if invalid_claim1:
                invalid_claims.append(invalid_claim1)

            if invalid_claim2:
                invalid_claims.append(invalid_claim2)

            previous_numbers_types.append((current_number, current_type))

        # 检测“权d+”或“权利要d+”的错误表述
        pattern1 = r"权\d+|权利要\d+"
        matches1 = re.findall(pattern1, text)
        if matches1:
            for match in matches1:
                invalid_claims.append(match + "表述错误")

        return invalid_claims

def claims_cite_files(directory):
    all_invalid_claims = []
    for file in os.listdir(directory):
        if file.lower().endswith(".txt") and "权利要求" in file:
            file_path = os.path.join(directory, file)
            invalid_claims = process_file(file_path)
            all_invalid_claims.extend(invalid_claims)
    return all_invalid_claims

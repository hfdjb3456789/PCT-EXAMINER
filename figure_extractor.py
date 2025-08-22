import os
import re
import pdfplumber
import chardet

#matched_figure1和matched_figure2是无论存在附图或其他情况均要返回的值，因此先进行不执行时的赋值“申请文件无附图”以避免运行错误
def figure_extractor_files(directory):
    matched_figure1 = "申請文件无附图"
    matched_figure2 = "申请文件无附图"

    for file in os.listdir(directory):
        if file.lower().endswith(".pdf") and "附图" in file:
            with pdfplumber.open(os.path.join(directory, file)) as pdf:
                pages = pdf.pages
                text = ""
                for page in pages:
                    text += page.extract_text() + "\n"
                    #print(text)

                matched_figure1 = extract_figure(text)

        if file.lower().endswith(".txt") and "说明书" in file:
            file_path = os.path.join(directory, file)
            encoding = detect_encoding(file_path)
            with open(os.path.join(directory, file), 'r', encoding=encoding,errors='ignore') as f:
                text = f.read()
                if "图" in text:
                  matched_figure2 = extract_strings(text)
                  matched_figure2 = sorted(list(set(matched_figure2)))

    return matched_figure1, matched_figure2


    # for sf in unique_string_figure:
    # print(sf)


def detect_encoding(file_path):
    with open(file_path, 'rb') as rawdata:
        result = chardet.detect(rawdata.read(50))  # 读取文件的前部分进行编码检测
    return result['encoding']


def extract_strings(text):
    pattern = r"(图\d{1,2})([\u4e00-\u9fa5a-zA-Z()（）、－-]{0,8})"
    matched_strings = re.findall(pattern, text)
    #processed_strings = [string[0] + re.sub(r"[\u4e00-\u9fa5、－-]", "", string[1]) for string in matched_strings]
    #processed_strings = [string[0] + string[1] for string in matched_strings]
    # 处理匹配到的字符串
    processed_strings = []
    for string in matched_strings:
        # 判断string[1]是否只包含中文及允许的标点符号，如果是，则将其设为空字符串
        if re.fullmatch(r"[\u4e00-\u9fa5]+", string[1]):
            processed_string = string[0]
        else:
            # 如果string[1]中包含英文字符或括号，我们保留这部分内容
            processed_string = string[0] + string[1]
        processed_strings.append(processed_string)
    unique_strings = list(dict.fromkeys(processed_strings))
    return unique_strings




def extract_figure(text):
    pattern = r"图 +\d+.*|图\d+.*|\(cid:3533\) +\d+.*|\(cid:3533\)\d+.*|\(cid:9728\)\d+.*|\(cid:9728\) +\d+.*"
    matched_figure = re.findall(pattern, text)
    processed_figure = [re.sub(r"\(cid:3533\)", "图", re.sub(r"\(cid:9728\)", "图", re.sub(r" ", "", figure))) for figure in matched_figure]
    return processed_figure

import pdfplumber
import os
import re


class IMGExtractor:
    def __init__(self, directory):
        self.directory = directory
        self.extracted_data = {}

   #按表格方式，如果表格单元格内存在文本，则提取表格单元格内的文本
    @staticmethod
    def extract_text_from_table(cell):
        if cell is not None:
            text = str(cell)
            if "WPABS_" in text or "CNTXT_" in text:
                return text
        return ""

    @staticmethod
    def extract_strings1_from_pdf(pdf_path):
        extracted_strings = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                for table in page.extract_tables():
                    for row in table:
                        for cell in row:
                            text = IMGExtractor.extract_text_from_table(cell)
                            #print(text)
                            if text:
                                text = text[text.find("WPABS_") + len("WPABS_"):text.find("IPC")]
                                #print(text)
                                matches = re.findall(
                                    r"([a-zA-Z]+\d+[a-zA-Z]\d) [a-zA-Z]\d (\d{8})|([a-zA-Z]+\d+[a-zA-Z]) [a-zA-Z] (\d{8})",
                                    text)
                                #print(matches)
                                for match in matches:
                                    if match[0]:
                                        replaced_string = re.sub(r"([a-zA-Z]+)(\d+)([a-zA-Z])(\d)", r"\1 \2 \3\4 ",
                                                                 match[0])
                                        replaced_string += match[1]
                                        extracted_strings.append(replaced_string)
                                    elif match[2]:
                                        replaced_string = re.sub(r"([a-zA-Z]+)(\d+)([a-zA-Z])", r"\1 \2 \3 ",
                                                                 match[2])
                                        replaced_string += match[3]
                                        extracted_strings.append(replaced_string)
        #print(extracted_strings)
        return extracted_strings

    # 获取申请人中文表述
    @staticmethod
    def extract_strings2_from_pdf(pdf_path):
        extracted_strings = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                for table in page.extract_tables():
                    for row in table:
                        for cell in row:
                            text = IMGExtractor.extract_text_from_table(cell)
                            #print(text)
                            if text:
                                text = text[text.find("CNTXT_") + len("CNTXT_"):text.find(
                                    "ENTXTC_|WPABS_|WPABSC_|ENTXT_")]
                                match = re.search(
                                    r"PA -\s+(\S.*)\s*([\s\S]*?)(.+ - )",
                                    text)
                                #print(match)
                                if match:
                                    if re.search(
                                            r'.+',
                                            match.group(2)):
                                        # 如果存在两个换行符间的大写英文字符，则执行以下操作
                                        string = match.group(1).rstrip() + " " + "等"
                                    else:
                                        # 如果不存在两个换行符间的大写英文字符，则执行以下操作
                                        string = match.group(1).rstrip()
                                    extracted_strings.append(string)
                                    break  # 只匹配一次后退出循环
        return extracted_strings

    # 获取申请人非中文表述
    @staticmethod
    def extract_strings3_from_pdf(pdf_path):
        extracted_strings = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                for table in page.extract_tables():
                    for row in table:
                        for cell in row:
                            text = IMGExtractor.extract_text_from_table(cell)
                            #print(text)
                            if text:
                                    #print(text)
                                    text = text[text.find("WPABS_") + len("WPABS_"):text.find("ENTXTC_|WPABS_|CNTXT_|ENTXT_")]
                                    #print(text)
                                    #text = re.sub(r'[\u4e00-\u9fa5]|\uf302', '', text)
                                    match = re.search(r"PA -\s+(\S.*)\s*([\s\S]*?)(.+ - )", text)
                                    if match:
                                        if re.search(r'[A-Z]', match.group(2)):
                                            # 如果存在两个换行符间的大写英文字符，则执行以下操作
                                            string = match.group(1).rstrip() + " " + "等"
                                        else:
                                            # 如果不存在两个换行符间的大写英文字符，则执行以下操作
                                            string = match.group(1).rstrip()
                                        extracted_strings.append(string)
                                        break  # 只匹配一次后退出循环
        #print(extracted_strings)
        return extracted_strings

    def extract_data(self):
        for root, dirs, files in os.walk(self.directory):
            if "截图" in dirs:
                screenshot_dir = os.path.join(root, "截图")
                for file in os.listdir(screenshot_dir):
                    #忽略.pdf的大小写
                    if file.lower().endswith(".pdf"):
                        pdf_path = os.path.join(screenshot_dir, file)
                        #print("PDF file:", pdf_path)
                        # 去除文件名的 ".pdf" 后缀
                        file = os.path.splitext(file)[0]
                        with pdfplumber.open(pdf_path) as pdf:
                            first_page_text = pdf.pages[0].extract_text()
                            #print(first_page_text)
                            if re.search(r'AP -\s+CN', first_page_text):
                                extracted_strings1 = self.extract_strings1_from_pdf(pdf_path)
                                extracted_strings2 = self.extract_strings2_from_pdf(pdf_path)
                                self.extracted_data[file] = {
                                    "同族": extracted_strings1,
                                    "申请人": extracted_strings2,
                                    "公开号": [],
                                    "公开日": [],
                                    "公开日带括号": [],
                                    "210同族": [],
                                    "对比文件信息": []
                                }
                            else:
                                extracted_strings1 = self.extract_strings1_from_pdf(pdf_path)
                                extracted_strings3 = self.extract_strings3_from_pdf(pdf_path)
                                self.extracted_data[file] = {
                                    "同族": extracted_strings1,
                                    "申请人": extracted_strings3,
                                    "公开号": [],
                                    "公开日": [],
                                    "公开日带括号": [],
                                    "210同族": [],
                                    "对比文件信息": []
                                }

                # 修改提取的数据
                for file_name, data in self.extracted_data.items():
                    extracted_strings1 = data.get("同族")
                    if extracted_strings1:
                        for family_list in extracted_strings1:
                            publication_number_list = re.findall(r'[A-Za-z]+ \d+ [A-Za-z]\d|[A-Za-z]+ \d+ [A-Za-z]',
                                                                 family_list)
                            data["公开号"].extend(list(publication_number_list))

                            publication_day = re.search(r'\d{8}$', family_list)
                            if publication_day:
                                publication_day = publication_day.group()
                                year = publication_day[:4]
                                month = publication_day[4:6]
                                day = publication_day[6:8]

                                publication_date_with_brackets = '{}-{}-{}'.format(year, month, day)
                                data["公开日带括号"].append(publication_date_with_brackets)

                                # 删除公开日键中的第5个或第7个数字
                                if month[0] == '0':
                                    month = month[1:]
                                if day[0] == '0':
                                    day = day[1:]

                                publication_date = '{}年{}月{}日'.format(year, month, day)
                                data["公开日"].append(publication_date)

                                # 添加210同族键值对
                                publication_info = '{} {}'.format(' '.join(publication_number_list), publication_date)
                                data["210同族"].append(publication_info)

                                # 添加对比文件信息键值对
                                compare_info = f"{data['公开号'][0]}（{data['申请人']}）{data['公开日'][0]}（{data['公开日带括号'][0]}）"
                                # 使用 replace 方法去掉单引号和中括号
                                compare_info = compare_info.replace("'", "").replace("[", "").replace("]", "")

                                data["对比文件信息"].append(compare_info)

    def get_extracted_data(self):
        return self.extracted_data

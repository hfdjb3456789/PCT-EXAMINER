import tkinter as tk
from tkinter.ttk import Progressbar, Label
from tkinter import font, filedialog, scrolledtext, messagebox, ttk, simpledialog
import webbrowser
import os
import subprocess

# 全局变量用于延迟导入的模块
_modules_loaded = False

def load_modules_if_needed():
    """按需加载模块"""
    global _modules_loaded
    if not _modules_loaded:
        try:
            global article_info_files, related_info_files, figure_extractor_files
            global abstract_extractor_files, IMGExtractor, claims_cite_files
            global claims_cite_other1_files, two_three_seven_i_files
            global abstract_prompt_files, search_report_files, search_report_exam, citation_inter_exam
            global two_one_zero_i_files, two_one_zero_ii_files, two_one_zero_iii_files
            global prompt_check, prompt_check_multi
            
            from article_info import article_info_files
            from related_info import related_info_files
            from figure_extractor import figure_extractor_files
            from abstract_extractor import abstract_extractor_files
            from img_extractor import IMGExtractor
            from claims_cite import claims_cite_files
            from claims_cite_other1 import claims_cite_other1_files
            from two_three_seven_i import two_three_seven_i_files
            from prompt import abstract_prompt_files,search_report_files,search_report_exam,citation_inter_exam
            from two_one_zero_i import two_one_zero_i_files
            from two_one_zero_ii import two_one_zero_ii_files
            from two_one_zero_iii import two_one_zero_iii_files
            from prompt_check import prompt_check
            from prompt_check_multi import prompt_check_multi  # 使用修复版本
            
            _modules_loaded = True
        except ImportError as e:
            messagebox.showerror("导入错误", f"无法导入必要模块: {e}")


def check_files_exist(directory):
    required_files = ['截图', '相关文件', '案件信息.pdf', '关联信息.pdf', '请求书.pdf', '摘要.txt', '权利要求.txt',
                      '说明书.txt']

    for file_name in required_files:
        file_path = os.path.join(directory, file_name)
        if not os.path.exists(file_path):
            return False

    return True


def process_and_display_extracted_data(extracted_data, text_widget):
    # Sort keys based on the first letter in descending order
    sorted_keys_first_letter = sorted(extracted_data.keys(), key=lambda x: x[0], reverse=True)

    # Sort keys based on the last numeric part in ascending order
    sorted_keys_last_digit_PX = sorted([key for key in sorted_keys_first_letter if key.startswith('PX')],
                                       key=lambda x: int(''.join(filter(str.isdigit, x))) if any(
                                           char.isdigit() for char in x) else float('inf'), reverse=False)
    sorted_keys_last_digit_D = sorted([key for key in sorted_keys_first_letter if key.startswith('D')],
                                      key=lambda x: int(''.join(filter(str.isdigit, x))) if any(
                                          char.isdigit() for char in x) else float('inf'), reverse=False)
    sorted_keys_last_digit_X = sorted([key for key in sorted_keys_first_letter if key.startswith('X')],
                                      key=lambda x: int(''.join(filter(str.isdigit, x))) if any(
                                          char.isdigit() for char in x) else float('inf'), reverse=False)
    sorted_keys_last_digit_Y = sorted([key for key in sorted_keys_first_letter if key.startswith('Y')],
                                      key=lambda x: int(''.join(filter(str.isdigit, x))) if any(
                                          char.isdigit() for char in x) else float('inf'), reverse=False)
    sorted_keys_last_digit_A = sorted([key for key in sorted_keys_first_letter if key.startswith('A')],
                                      key=lambda x: int(''.join(filter(str.isdigit, x))) if any(
                                          char.isdigit() for char in x) else float('inf'), reverse=False)

    sorted_keys_last_digit = sorted_keys_last_digit_PX + sorted_keys_last_digit_D + sorted_keys_last_digit_X + sorted_keys_last_digit_Y + sorted_keys_last_digit_A

    # 遍历排序后的数据并插入到文本窗口中
    text_widget.insert(tk.END, f"\n\n210相关文件：\n")
    for key in sorted_keys_last_digit:
        value = extracted_data[key]
        text_widget.insert(tk.END, f"{key}: ")
        text_widget.insert(tk.END, f"{value['对比文件信息'][0]}\n")

    text_widget.insert(tk.END, f"\n\n210同族：\n")
    for key in sorted_keys_last_digit:
        value = extracted_data[key]
        text_widget.insert(tk.END, f"{key}: ")
        same_family_list = value['210同族']
        formatted_result = ", ".join(same_family_list)
        text_widget.insert(tk.END, f"{formatted_result}\n")


def display_related_info(info):
    for title, data in info.items():
        text_widget.insert(tk.END, f"\n\n{title}:\n")
        for key, value in data.items():
            text_widget.insert(tk.END, f"{key}: {value}\n")


def open_file1():
    load_modules_if_needed()  # 延迟加载模块
    # 清除之前文本
    text_widget.delete(1.0, tk.END)

    directory = filedialog.askdirectory(title="撰写辅助")
    if directory:
        # Check if required files exist
        if not check_files_exist(directory):
            text_widget.delete(1.0, tk.END)
            text_widget.insert(tk.END, "文件缺失或文件命名错误\n")
            return

        # 获取案件信息中的文件清单py内容
        extracted_info = article_info_files(directory)

        # 获取关联信息、请求书、优先权1文件py内容
        related_info_final = related_info_files(directory)

        # 获取提取附图的PY文件
        figure_extractor = figure_extractor_files(directory)

        # 获取摘要相关问题的PY文件
        abstract_extractor = abstract_extractor_files(directory)

        # 从img_extractor中导入IMGExtractor以获取相关py内容
        extractor = IMGExtractor(directory)
        extractor.extract_data()
        extracted_data = extractor.get_extracted_data()

        # 获取权利要求引用问题的py文件
        claims_cite = claims_cite_files(directory)

        # 获取权利要求其他引用问题的py文件
        claims_cite_other1 = claims_cite_other1_files(directory)

        # 文件清单将字典换行显示
        text_widget.insert(tk.END, f"案件信息文件清单：\n")
        for match in extracted_info:
            text_widget.insert(tk.END, f"{match}\n")
        # 调用函数进行关联信息、请求书、优先权1相关信息的显示
        display_related_info(related_info_final)

        #附图中的附图图号
        # 检查 figure_extractor 是否为 None
        if figure_extractor is not None and len(figure_extractor) > 0:
            text_widget.insert(tk.END, f"\n附图中的图号：\n")
            if isinstance(figure_extractor[0], list):
                figure_figure_extractor = ", ".join(figure_extractor[0])
            else:
                figure_figure_extractor = figure_extractor[0]
            text_widget.insert(tk.END, f"{figure_figure_extractor}\n")
        else:
            text_widget.insert(tk.END, "\n附图中的图号：无\n")
        # 说明书中的附图图号
        text_widget.insert(tk.END, f"\n说明书中的图号：\n")
        if isinstance(figure_extractor[1], list):
            figure_desc_extractor = ", ".join(figure_extractor[1])
        else:
            figure_desc_extractor = figure_extractor[1]
        text_widget.insert(tk.END, f"{figure_desc_extractor}\n")

        # 摘要问题显示
        text_widget.insert(tk.END,
                           f"\n\n摘要问题（重复字词、结尾未加句号、所述|本申请|实施例|它|本发明|该公开）：\n")
        text_widget.insert(tk.END, f"{abstract_extractor[0]}\n")
        text_widget.insert(tk.END, f"摘要修改参考技术术语(请注意是否存在说明书撰写所带来的同一技术术语存在不同附图标记问题（填写前在参考技术术语中使用\"Ctrl+f\"查找））：\n")
        # 摘要技术术语去除列表形式（列表的括号和逗号）
        abstract_technical_word = abstract_extractor[1]
        formatted_result = ", ".join(abstract_technical_word)
        text_widget.insert(tk.END, f"{formatted_result}\n\n\n")

        # 检索报告辅助撰写
        search_report1 = search_report_files(directory)
        text_widget.insert(tk.END, f"检索的最低限度文献（标明分类系统和分类号）\n")
        text_widget.insert(tk.END, f"IPC：{search_report1[0]['分类号']}\n\n\n")
        text_widget.insert(tk.END,
                           f"210电子数据库撰写辅助：\n"
                           f"CNABS;CNTXT;CNKI;VEN;USTXT;WOTXT;GBTXT;JPTXT;EPTXT;ENTXTC;Web of Science:{search_report1[1]}，【】，\n\n")

        # 调用函数进行相关文件和210同族显示
        process_and_display_extracted_data(extracted_data, text_widget)

        # 进行权利要求多引多和非择一引用的显示
        text_widget.insert(tk.END, f"\n\n237第VII项中的权利要求引用问题（请进一步结合系统自带检查和Finder）：\n")
        for match in claims_cite:
            text_widget.insert(tk.END, f"{match}\n")

        # 其他权利要求引用问题
        text_widget.insert(tk.END, f"\n\n237第VIII项涉及的其他权利要求引用问题（请进一步结合系统自带检查和Finder）：\n")
        for match in claims_cite_other1:
            text_widget.insert(tk.END, f"{match}\n")


def open_file2():
    load_modules_if_needed()  # 延迟加载模块
    # 清除之前文本
    text_widget.delete(1.0, tk.END)

    directory = filedialog.askdirectory(title="210 CHECK")
    if directory:

        #210表头页码和著录项目检查
        two_one_zero_i = two_one_zero_i_files(directory)
        text_widget.insert(tk.END, f"表头信息：\n{two_one_zero_i}\n\n")

        #210报告的基础勾选检查
        two_one_zero_ii = two_one_zero_ii_files(directory)[0]
        text_widget.insert(tk.END, f"1.报告的基础：\n{two_one_zero_ii}\n\n")

        # 210报告的主题的分类后的检查
        two_one_zero_iii = two_one_zero_iii_files(directory)
        text_widget.insert(tk.END, f"\n{two_one_zero_iii}\n\n")

        #210表人工检查其他问题
        text_widget.insert(tk.END, f"请继续人工检查210表的其他问题\n")


def open_file3():
    load_modules_if_needed()  # 延迟加载模块
    # 清除之前文本
    text_widget.delete(1.0, tk.END)

    directory = filedialog.askdirectory(title="237 CHECK")
    if directory:

        # 获取权利要求引用问题的py文件
        two_three_seven_i = two_three_seven_i_files(directory)
        # 237表头信息问题确定/237引证和解释中对比文件公开问题显示
        text_widget.insert(tk.END, f"{two_three_seven_i}")

        # 237表人工检查其他问题
        text_widget.insert(tk.END, f"\n\n请继续人工检查237表的其他问题\n")

def open_file4():
    load_modules_if_needed()  # 延迟加载模块
    prompt_check(text_widget)

# 新增的批量处理函数
def open_file5():
    load_modules_if_needed()  # 延迟加载模块
    prompt_check_multi(text_widget)


def open_instructions():
    current_directory = os.path.dirname(os.path.abspath(__file__))
    instructions_path = os.path.join(current_directory, "操作说明.pdf")

    if os.path.exists(instructions_path):
        # 使用默认的PDF阅读器打开文件
        subprocess.Popen(["start", "", instructions_path], shell=True)
    else:
        text_widget.delete(1.0, tk.END)
        text_widget.insert(tk.END, "找不到操作说明文件\n请解释")


def setup_delayed_components():
    """延迟设置非关键组件"""
    # 获取到"PCT参考"文件夹的路径
    folder_path = os.path.join(os.path.dirname(__file__), "PCT参考")
    
    # 检查文件夹是否存在且为目录
    if os.path.exists(folder_path) and os.path.isdir(folder_path):
        # 使用文件夹内容填充treeview部件
        populate_treeview("", folder_path)


# 创建主窗口
root = tk.Tk()
root.title("PCT EXAMINER V1.9")
root.geometry("1000x600")

# 立即显示窗口
root.update()

# 使用所需的字体族和大小创建Font对象
custom_font = tk.font.Font(family="SimSun", size=15)

def run_program(current_button):
    progress_bar.start()
    try:
        if current_button == "button1":
            open_file1()
        elif current_button == "button2":
            open_file2()
        elif current_button == "button3":
            open_file3()
        elif current_button == "button4":
            open_file4()
        elif current_button == "button5":  # 新增按钮处理
            open_file5()
    except Exception as e:
        text_widget.insert(tk.END, f"程序运行错误: {str(e)}\n请进行PCT人工核查\n")
        print(f"Error in run_program: {e}")
    finally:
        progress_bar.stop()  # 确保进度条停止


# 创建进度条
progress_bar = Progressbar(root, orient='horizontal', length=200, mode='determinate')

# 显示进度条
progress_bar.pack()


def populate_treeview(parent, path):
    for item in os.listdir(path):
        item_path = os.path.abspath(os.path.join(path, item))
        if os.path.isdir(item_path):
            # 注意：tags参数应该是一个元组或列表
            folder_id = treeview.insert(parent, "end", text=item, tags=(item_path,))
            populate_treeview(folder_id, item_path)
        else:
            treeview.insert(parent, "end", text=item, tags=(item_path,))

def open_file_treeview(event):
    selected_item = treeview.focus()
    # 直接从选中项的tags属性获取文件路径
    file_path = treeview.item(selected_item)["tags"][0]
    if os.path.isfile(file_path):
        os.startfile(file_path)

#右键保存text_widget内的文本
def on_right_click(event):
    text_widget.focus()  # 确保文本框获取焦点
    context_menu = tk.Menu(text_widget, tearoff=0)
    # 设置菜单项的字体大小
    context_menu.configure(font=custom_font)
    context_menu.add_command(label="复制", command=lambda: text_widget.event_generate("<<Copy>>"))
    context_menu.add_command(label="剪切", command=lambda: text_widget.event_generate("<<Cut>>"))
    context_menu.add_command(label="粘贴", command=lambda: text_widget.event_generate("<<Paste>>"))
    context_menu.add_command(label="保存", command=save_text)
    context_menu.add_separator()
    context_menu.add_command(label="翻译", command=lambda: translate_text(text_widget.get("sel.first", "sel.last")))
    context_menu.add_command(label="术语格式化", command=lambda: format_terms(text_widget))
    context_menu.add_separator()
    context_menu.add_command(label="AI CHECK+", command=open_chatglm)
    context_menu.tk_popup(event.x_root, event.y_root)

def find_text(event):
    # 获取用户输入的查找内容
    search_text = simpledialog.askstring("Find", "Enter text to find:")

    if search_text:
        # 清除之前的标记
        text_widget.tag_remove("found", "1.0", tk.END)

        start_index = "1.0"
        while True:
            found_index = text_widget.search(search_text, start_index, stopindex=tk.END, nocase=True)
            if not found_index:
                break
            end_index = f"{found_index}+{len(search_text)}c"
            text_widget.tag_add("found", found_index, end_index)
            text_widget.tag_configure("found", background="red")
            start_index = end_index
        if text_widget.tag_ranges("found"):
            first_index = text_widget.tag_ranges("found")[0]
            text_widget.mark_set("insert", first_index)
            text_widget.see(first_index)
            text_widget.focus_set()
        else:
            messagebox.showinfo("Not Found", f"Could not find '{search_text}'")


#文本保存提示
def save_text():
    file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
    if file_path:
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(text_widget.get("1.0", tk.END))
        messagebox.showinfo("保存成功", "文件已成功保存。")


#术语翻译
def translate_text(selected_text):
    # 在这里可以编写代码将选定的文本传递给deepl的界面进行翻译
    # 使用webbrowser打开deepl的网页，并将选定的文本作为参数传递
    deepl_url = "https://www.deepl.com/translator#zh/en/" + selected_text
    webbrowser.open(deepl_url)

#术语格式化
def format_terms(text_widget):
    selected_text = text_widget.get("sel.first", "sel.last")
    formatted_text = selected_text.replace(", ", "，").replace("， ", "，").replace(",　", "，").replace("【", "").replace("】", "").replace("[", "").replace("]", "")
    text_widget.insert("sel.first", formatted_text)
    text_widget.delete("sel.first", "sel.last")  # 删除原选定内容


#AI CHECK+
def open_chatglm(event=None):
    webbrowser.open_new_tab("https://chatglm.cn")


# Create a frame to contain buttons and place them side by side
button_frame = tk.Frame(root)
button_frame.pack(side=tk.TOP, anchor=tk.W)


# 创建打开文件夹的按钮
button1 = tk.Button(button_frame, text="撰写辅助", command=lambda: run_program("button1"), font=custom_font)
button1.pack(side=tk.LEFT)

# 创建打开文件夹的按钮
button2 = tk.Button(button_frame, text="210 CHECK", command=lambda: run_program("button2"), font=custom_font)
button2.pack(side=tk.LEFT)

# 创建打开文件夹的按钮
button3 = tk.Button(button_frame, text="237 CHECK", command=lambda: run_program("button3"), font=custom_font)
button3.pack(side=tk.LEFT)

# 创建打开文件夹的按钮
button4 = tk.Button(button_frame, text="CHECK+ PROMPT", command=lambda: run_program("button4"), font=custom_font)
button4.pack(side=tk.LEFT)

# 新增的批量处理按钮
button5 = tk.Button(button_frame, text="CHECK+ MULTI", command=lambda: run_program("button5"), font=custom_font)
button5.pack(side=tk.LEFT)

# Create button for operation instructions
button_instructions = tk.Button(button_frame, text="操作说明", command=open_instructions, font=custom_font)
button_instructions.pack(side=tk.LEFT)


# Create the folder display
folder_frame = tk.Frame(root)
folder_frame.pack(side=tk.RIGHT, expand=True, fill="both")

# 使用 ttk.Style 定制 Treeview 的样式
style = ttk.Style()
style.configure("Custom.Treeview")

# 创建treeview部件
treeview = ttk.Treeview(folder_frame, style="Custom.Treeview")
treeview.pack(side=tk.LEFT, expand=True, fill="both")

# 绑定双击事件以打开文件
treeview.bind("<Double-1>", open_file_treeview)


# Create scrolled text widget
text_widget = scrolledtext.ScrolledText(root, wrap=tk.WORD,font=custom_font, height=500,width=150)
text_widget.pack(expand=True, fill="both")

text_widget.bind("<Button-3>", on_right_click)  # 绑定鼠标右键点击事件
# 绑定 Ctrl + F 快捷键到查找功能
root.bind("<Control-f>", find_text)

# 延迟加载非关键组件
root.after(100, setup_delayed_components)

root.mainloop()

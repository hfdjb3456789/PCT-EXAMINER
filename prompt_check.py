import tkinter as tk
from tkinter import filedialog
from prompt import abstract_prompt_files, search_report_exam, citation_inter_exam
from two_one_zero_i import two_one_zero_i_files
from two_one_zero_ii import two_one_zero_ii_files
from two_one_zero_iii import two_one_zero_iii_files
from two_three_seven_i import two_three_seven_i_files
import requests
import json
import os

def get_210_check_content(directory):
    """获取210检查内容"""
    result_parts = []
    
    # 210表头页码和著录项目检查
    two_one_zero_i = two_one_zero_i_files(directory)
    result_parts.append(f"表头信息：\n{two_one_zero_i}")
    
    # 210报告的基础勾选检查
    two_one_zero_ii = two_one_zero_ii_files(directory)[0]
    result_parts.append(f"1.报告的基础：\n{two_one_zero_ii}")
    
    # 210报告的主题的分类后的检查
    two_one_zero_iii = two_one_zero_iii_files(directory)
    result_parts.append(f"{two_one_zero_iii}")
    
    # 210表人工检查其他问题
    result_parts.append("请继续人工检查210表的其他问题")
    
    return "\n\n".join(result_parts)

def get_237_check_content(directory):
    """获取237检查内容"""
    result_parts = []
    
    # 237表头信息及引证和解释中对比文件公开问题
    two_three_seven_i = two_three_seven_i_files(directory)
    result_parts.append(f"{two_three_seven_i}")
    
    # 237表人工检查其他问题
    result_parts.append("请继续人工检查237表的其他问题")
    
    return "\n\n".join(result_parts)

def load_txt_file(filename):
    """从同一文件夹内加载txt文件内容"""
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(current_dir, filename)
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read().strip()
        return content if content else None
    except FileNotFoundError:
        print(f"错误：找不到文件 {filename}")
        return None
    except Exception as e:
        print(f"读取文件 {filename} 时出错: {e}")
        return None

def generate_text(prompt, model=None, base_url="http://192.168.61.5:11434"):
    """调用Ollama接口生成文本（流式）"""
    if model is None:
        model = load_txt_file("model.txt")
        if model is None:
            model = "qwen3:32b"
    
    url = f"{base_url}/api/generate"
    headers = {"Content-Type": "application/json"}
    data = {"model": model, "prompt": prompt, "stream": True}
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=100, stream=True)
        response.raise_for_status()
        
        full_response = ""
        for line in response.iter_lines():
            if line:
                try:
                    json_response = json.loads(line.decode('utf-8'))
                    if 'response' in json_response:
                        full_response += json_response['response']
                    if json_response.get('done', False):
                        break
                except json.JSONDecodeError:
                    continue
        
        return full_response
    except requests.exceptions.RequestException as e:
        return f"请求出错: {e}"

def prompt_check(text_widget):
    text_widget.delete(1.0, tk.END)
    directory = filedialog.askdirectory(title="prompt")
    if not directory:
        text_widget.insert(tk.END, "未选择文件夹\n")
        return

    text_widget.insert(tk.END, "开始处理文件...\n\n")
    text_widget.update()

    try:
        # 获取210和237检查内容
        check_210_content = get_210_check_content(directory)
        check_237_content = get_237_check_content(directory)
        
        # 获取其他内容
        abstract_content = abstract_prompt_files(directory)
        search_report = search_report_exam(directory)
        citation_content = citation_inter_exam(directory)

        # **完全依赖full_prompt.txt模板文件**
        prompt_template = load_txt_file("full_prompt.txt")
        
        if prompt_template is None:
            text_widget.insert(tk.END, "错误：无法加载full_prompt.txt模板文件！\n")
            text_widget.insert(tk.END, "请确保full_prompt.txt文件存在于程序目录中。\n")
            return

        # 构建完整prompt，支持所有可能的占位符
        try:
            full_prompt = prompt_template.format(
                check_210_content=check_210_content,
                check_237_content=check_237_content,
                abstract_content=abstract_content,
                search_report_0=search_report[0],
                search_report_1=search_report[1],
                citation_content=citation_content
            )
        except KeyError as e:
            text_widget.insert(tk.END, f"模板格式错误：缺少占位符 {e}\n")
            text_widget.insert(tk.END, "请检查full_prompt.txt文件中的占位符格式。\n")
            return

        # **直接调用大模型分析，不显示原始内容**
        text_widget.insert(tk.END, "模板加载成功，正在调用AI分析...\n")
        text_widget.insert(tk.END, "这可能需要一些时间，请耐心等待...\n\n")
        text_widget.update()
        
        result = generate_text(full_prompt)
        
        # **只显示AI分析结果**
        text_widget.insert(tk.END, "="*80 + "\n")
        text_widget.insert(tk.END, "基于full_prompt.txt模板的AI分析结果：\n")
        text_widget.insert(tk.END, "="*80 + "\n\n")
        text_widget.insert(tk.END, f"{result}\n")

        text_widget.insert(tk.END, "\n" + "="*80 + "\n")
        text_widget.insert(tk.END, "AI分析完成！\n")
        text_widget.see(tk.END)

    except Exception as e:
        text_widget.insert(tk.END, f"\n处理过程中出现错误: {str(e)}\n")
        print(f"Error in prompt_check: {e}")

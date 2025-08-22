import tkinter as tk
from tkinter import filedialog, messagebox
from prompt import abstract_prompt_files, search_report_exam, citation_inter_exam
import requests
import json
import time
import urllib3

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def generate_text(prompt, model="Qwen/Qwen3-8B", api_key="sk-qhmygvjuxpmjmaaslqgdrpwaexuwefpaaymmnnrubptoumag", retry_count=3):
    """
    调用硅基流动接口生成文本，带重试机制
    """
    url = "https://api.siliconflow.cn/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3,  # 降低温度提高一致性
        "max_tokens": 4096,
        "stream": False,
        "top_p": 0.9
    }
    
    for attempt in range(retry_count):
        try:
            response = requests.post(
                url, 
                headers=headers, 
                json=data, 
                timeout=(15, 180),  # 增加超时时间
                proxies={"http": None, "https": None},
                verify=False
            )
            
            # 检查HTTP状态码
            if response.status_code == 429:
                wait_time = min(2 ** attempt, 30)  # 指数退避，最大30秒
                print(f"速率限制，等待 {wait_time} 秒后重试...")
                time.sleep(wait_time)
                continue
            elif response.status_code == 401:
                return "错误：API密钥无效，请检查密钥是否正确"
            elif response.status_code == 400:
                return "错误：请求参数有误"
            elif response.status_code == 500:
                print(f"服务器错误，第 {attempt + 1} 次重试...")
                if attempt < retry_count - 1:
                    time.sleep(5)
                    continue
                return "错误：服务器内部错误"
            
            response.raise_for_status()
            
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content']
                if content and content.strip():
                    return content
                else:
                    return "错误：获取到空响应"
            else:
                return "错误：响应格式异常"
                
        except requests.exceptions.Timeout:
            print(f"请求超时，第 {attempt + 1} 次重试...")
            if attempt < retry_count - 1:
                time.sleep(3)
                continue
        except requests.exceptions.ConnectionError:
            print(f"连接错误，第 {attempt + 1} 次重试...")
            if attempt < retry_count - 1:
                time.sleep(5)
                continue
        except requests.exceptions.RequestException as e:
            print(f"请求异常: {e}")
            if attempt < retry_count - 1:
                time.sleep(2)
                continue
        except json.JSONDecodeError:
            print(f"JSON解析错误，第 {attempt + 1} 次重试...")
            if attempt < retry_count - 1:
                time.sleep(2)
                continue
        except Exception as e:
            return f"未知错误: {str(e)}"
    
    return "错误：多次重试后仍然失败，请检查网络连接"

def update_progress(text_widget, message):
    """更新进度信息"""
    text_widget.insert(tk.END, f"[{time.strftime('%H:%M:%S')}] {message}\n")
    text_widget.update()
    text_widget.see(tk.END)

def prompt_check(text_widget):
    """主要的检查函数，增强了错误处理和用户体验"""
    text_widget.delete(1.0, tk.END)

    directory = filedialog.askdirectory(title="选择包含检查文件的文件夹")
    if not directory:
        text_widget.insert(tk.END, "未选择文件夹，操作已取消\n")
        return

    try:
        update_progress(text_widget, "开始处理文件...")
        
        # 获取所有需要检查的内容
        update_progress(text_widget, "正在读取原始摘要文件...")
        abstract_content = abstract_prompt_files(directory)
        
        update_progress(text_widget, "正在读取搜索报告文件...")
        search_report = search_report_exam(directory)
        
        update_progress(text_widget, "正在读取引证文件...")
        citation_content = citation_inter_exam(directory)
        
        # 验证数据完整性
        if not abstract_content or not search_report or not citation_content:
            text_widget.insert(tk.END, "警告：部分文件内容为空，请检查文件是否正确\n")
        
        # 构建完整的prompt
        full_prompt = f"""
请对以下四个部分的内容进行全面检查，检查项目包括：中文音似错误、中文形似错误、中文文本错误、语句是否通顺、中文和英文拼写错误。对于第三部分还需要检查英文逗号、以及逗号和空格连用的形式。

请按照以下格式输出检查结果：

【第一部分：原始摘要检查结果】
（检查结果）

【第二部分：修改后摘要检查结果】
（检查结果）

【第三部分：210电子数据库检查结果】
（检查结果）

【第四部分：237引证与解释对比文件检查结果】
（检查结果）

【总体评估】
（整体评估和建议）

以下是需要检查的内容：

第一部分：原始摘要内容
{abstract_content}

第二部分：修改后摘要内容
{search_report[0] if isinstance(search_report, (list, tuple)) and len(search_report) > 0 else search_report}

第三部分：210电子数据库内容
{search_report[1] if isinstance(search_report, (list, tuple)) and len(search_report) > 1 else ""}

第四部分：237引证与解释对比文件内容
{citation_content}
"""
        
        update_progress(text_widget, "正在调用硅基流动Qwen3-8B模型进行全面检查...")
        update_progress(text_widget, "这可能需要1-3分钟，请耐心等待...")
        
        # 调用API
        start_time = time.time()
        result = generate_text(full_prompt)
        end_time = time.time()
        
        # 显示原始内容
        text_widget.insert(tk.END, "\n" + "="*80 + "\n")
        text_widget.insert(tk.END, "原始检查内容：\n")
        text_widget.insert(tk.END, "="*80 + "\n\n")
        
        text_widget.insert(tk.END, "第一部分：原始摘要内容\n")
        text_widget.insert(tk.END, f"{abstract_content}\n\n")
        
        text_widget.insert(tk.END, "第二部分：修改后摘要内容\n")
        if isinstance(search_report, (list, tuple)) and len(search_report) > 0:
            text_widget.insert(tk.END, f"{search_report[0]}\n\n")
        else:
            text_widget.insert(tk.END, f"{search_report}\n\n")
        
        text_widget.insert(tk.END, "第三部分：210电子数据库内容\n")
        if isinstance(search_report, (list, tuple)) and len(search_report) > 1:
            text_widget.insert(tk.END, f"{search_report[1]}\n\n")
        else:
            text_widget.insert(tk.END, "无数据\n\n")
        
        text_widget.insert(tk.END, "第四部分：237引证与解释对比文件内容\n")
        text_widget.insert(tk.END, f"{citation_content}\n\n")
        
        # 显示分析结果
        text_widget.insert(tk.END, "="*80 + "\n")
        text_widget.insert(tk.END, "硅基流动Qwen3-8B模型分析结果：\n")
        text_widget.insert(tk.END, "="*80 + "\n\n")
        text_widget.insert(tk.END, f"{result}\n")
        
        # 显示完成信息
        text_widget.insert(tk.END, "\n" + "="*80 + "\n")
        processing_time = end_time - start_time
        text_widget.insert(tk.END, f"所有检查完成！处理耗时：{processing_time:.1f}秒\n")
        text_widget.see(tk.END)
        
        # 成功完成提示
        messagebox.showinfo("处理完成", f"文档检查已完成！\n处理时间：{processing_time:.1f}秒")
        
    except FileNotFoundError as e:
        error_msg = f"文件未找到: {str(e)}"
        text_widget.insert(tk.END, f"\n错误：{error_msg}\n")
        messagebox.showerror("文件错误", error_msg)
    except PermissionError as e:
        error_msg = f"文件权限错误: {str(e)}"
        text_widget.insert(tk.END, f"\n错误：{error_msg}\n")
        messagebox.showerror("权限错误", error_msg)
    except Exception as e:
        error_msg = f"处理过程中出现错误: {str(e)}"
        text_widget.insert(tk.END, f"\n错误：{error_msg}\n")
        print(f"Error in prompt_check: {e}")
        messagebox.showerror("处理错误", error_msg)

# 可选：添加测试连接函数
def test_api_connection(api_key="sk-qhmygvjuxpmjmaaslqgdrpwaexuwefpaaymmnnrubptoumag"):
    """测试API连接是否正常"""
    test_prompt = "请回复'连接测试成功'"
    result = generate_text(test_prompt, api_key=api_key)
    return "连接测试成功" in result or "成功" in result

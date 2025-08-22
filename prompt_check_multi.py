import os
import pandas as pd
from tkinter import filedialog, messagebox
import tkinter as tk
from datetime import datetime
from prompt_check import get_210_check_content, get_237_check_content, load_txt_file, generate_text
from prompt import abstract_prompt_files, search_report_exam, citation_inter_exam


def get_single_folder_prompt_result(directory):
    """
    获取单个文件夹的prompt_check结果
    不依赖GUI，直接返回处理结果
    """
    try:
        # 保存当前工作目录
        original_cwd = os.getcwd()
        
        # 切换到目标目录
        os.chdir(directory)
        
        # 获取210和237检查内容
        check_210_content = get_210_check_content(directory)
        check_237_content = get_237_check_content(directory)
        
        # 获取其他内容
        abstract_content = abstract_prompt_files(directory)
        search_report = search_report_exam(directory)
        citation_content = citation_inter_exam(directory)

        # 加载prompt模板
        prompt_template = load_txt_file("full_prompt.txt")
        
        if prompt_template is None:
            return "错误：无法加载full_prompt.txt模板文件"

        # 构建完整prompt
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
            return f"模板格式错误：缺少占位符 {e}"

        # 调用大模型分析
        result = generate_text(full_prompt)
        
        # 恢复工作目录
        os.chdir(original_cwd)
        
        return result
        
    except Exception as e:
        # 确保恢复工作目录
        try:
            os.chdir(original_cwd)
        except:
            pass
        return f"处理错误: {str(e)}"


def prompt_check_multi(text_widget):
    """
    批量处理多个文件夹的prompt_check功能
    """
    # 清除之前文本
    text_widget.delete(1.0, tk.END)
    text_widget.insert(tk.END, "开始批量处理...\n")
    text_widget.update()
    
    # 选择总文件夹
    main_directory = filedialog.askdirectory(title="选择包含多个子文件夹的总文件夹")
    if not main_directory:
        text_widget.insert(tk.END, "未选择文件夹，操作取消。\n")
        return
    
    # 获取所有子文件夹（一级文件夹）
    subdirectories = []
    for item in os.listdir(main_directory):
        item_path = os.path.join(main_directory, item)
        if os.path.isdir(item_path):
            subdirectories.append(item_path)
    
    if not subdirectories:
        text_widget.insert(tk.END, "在选择的文件夹中未找到子文件夹。\n")
        return
    
    text_widget.insert(tk.END, f"找到 {len(subdirectories)} 个子文件夹，开始处理...\n")
    text_widget.update()
    
    # 存储结果的列表
    results = []
    
    # 逐一处理每个子文件夹
    for i, subdirectory in enumerate(subdirectories, 1):
        folder_name = os.path.basename(subdirectory)
        text_widget.insert(tk.END, f"正在处理第 {i}/{len(subdirectories)} 个文件夹: {folder_name}\n")
        text_widget.update()  # 更新界面显示
        
        try:
            # 调用修改后的函数获取结果
            result = get_single_folder_prompt_result(subdirectory)
            
            # 存储结果
            results.append({
                '文件夹名称': folder_name,
                '处理结果': result
            })
            
            text_widget.insert(tk.END, f"文件夹 {folder_name} 处理完成。\n")
            text_widget.update()
            
        except Exception as e:
            # 如果处理出错，记录错误信息
            error_message = f"处理错误: {str(e)}"
            results.append({
                '文件夹名称': folder_name,
                '处理结果': error_message
            })
            text_widget.insert(tk.END, f"文件夹 {folder_name} 处理出错: {str(e)}\n")
            text_widget.update()
    
    # 使用GUI弹出框选择Excel保存路径
    try:
        # 生成默认文件名（包含时间戳）
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_filename = f"批量处理结果_{timestamp}.xlsx"
        
        # 弹出保存文件对话框
        excel_filepath = filedialog.asksaveasfilename(
            title="选择Excel文件保存位置",
            defaultextension=".xlsx",
            initialfile=default_filename,
            filetypes=[
                ("Excel文件", "*.xlsx"),
                ("Excel文件(旧版)", "*.xls"),
                ("所有文件", "*.*")
            ]
        )
        
        # 如果用户取消了保存操作
        if not excel_filepath:
            text_widget.insert(tk.END, "\n用户取消了保存操作。\n")
            return
        
        # 创建DataFrame并保存Excel文件
        df = pd.DataFrame(results)
        df.to_excel(excel_filepath, index=False, engine='openpyxl')
        
        text_widget.insert(tk.END, f"\n批量处理完成！\n")
        text_widget.insert(tk.END, f"结果已保存到: {excel_filepath}\n")
        text_widget.insert(tk.END, f"共处理 {len(subdirectories)} 个文件夹。\n")
        
        # 显示成功消息框
        messagebox.showinfo("处理完成", f"批量处理完成！\n结果已保存到:\n{excel_filepath}")
        
    except Exception as e:
        error_msg = f"保存Excel文件时出错: {str(e)}"
        text_widget.insert(tk.END, f"\n{error_msg}\n")
        messagebox.showerror("保存错误", error_msg)

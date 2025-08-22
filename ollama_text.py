import requests
import json
import time

def test_ollama_connection(base_url="http://192.168.61.5:11434"):
    """
    测试Ollama连接和API调用的简单代码
    """
    print("=== Ollama连接测试 ===")
    
    # 1. 测试服务器连通性
    print("1. 测试服务器连通性...")
    try:
        health_url = f"{base_url}/api/tags"
        response = requests.get(health_url, timeout=5)
        print(f"   状态码: {response.status_code}")
        if response.status_code == 200:
            models = response.json().get('models', [])
            print(f"   可用模型数量: {len(models)}")
            for model in models[:3]:  # 只显示前3个
                print(f"   - {model.get('name', 'unknown')}")
        else:
            print(f"   服务器响应异常: {response.text}")
    except Exception as e:
        print(f"   连接失败: {e}")
        return False
    
    # 2. 测试非流式API调用
    print("\n2. 测试非流式API调用...")
    try:
        url = f"{base_url}/api/generate"
        data = {
            "model": "qwen3:32b",
            "prompt": "你好，请回复'测试成功'",
            "stream": False
        }
        
        start_time = time.time()
        response = requests.post(url, json=data, timeout=30)
        end_time = time.time()
        
        print(f"   响应时间: {end_time - start_time:.2f}秒")
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"   响应内容: {result.get('response', '无响应')}")
            print("   ✓ 非流式调用成功")
        else:
            print(f"   错误响应: {response.text}")
            
    except Exception as e:
        print(f"   非流式调用失败: {e}")
    
    # 3. 测试流式API调用
    print("\n3. 测试流式API调用...")
    try:
        data = {
            "model": "qwen3:32b", 
            "prompt": "数到3：",
            "stream": True
        }
        
        response = requests.post(url, json=data, timeout=30, stream=True)
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            full_response = ""
            chunk_count = 0
            
            for line in response.iter_lines():
                if line:
                    try:
                        json_data = json.loads(line.decode('utf-8'))
                        if 'response' in json_data:
                            full_response += json_data['response']
                            chunk_count += 1
                        if json_data.get('done', False):
                            break
                    except json.JSONDecodeError as e:
                        print(f"   JSON解析错误: {e}")
                        print(f"   原始数据: {line}")
            
            print(f"   接收到 {chunk_count} 个数据块")
            print(f"   完整响应: {full_response}")
            print("   ✓ 流式调用成功")
        else:
            print(f"   流式调用失败: {response.text}")
            
    except Exception as e:
        print(f"   流式调用异常: {e}")
    
    print("\n=== 测试完成 ===")

# 运行测试
if __name__ == "__main__":
    # 你可以修改这个URL为你的Ollama服务地址
    test_ollama_connection("http://192.168.61.5:11434")

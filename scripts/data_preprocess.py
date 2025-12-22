
# 此脚本为ai生成，用于清洗整合数据集

import os
import pandas as pd
import random
import time
import requests
from typing import List, Optional

# ========== 适配你的本地路径 ==========
# 数据集目录：scripts的同级目录下的data/pretrain_data
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))  # scripts目录
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)  # MailAssistant根目录
DATA_DIR = os.path.join(PROJECT_DIR, "data", "pretrain_data")  # 数据集存放目录
OUTPUT_FILE = os.path.join(DATA_DIR, "processed_mail_data.csv")  # 输出文件

# 随机种子，保证结果可复现
random.seed(42)

# ========== Deepseek API配置 ==========
SYSTEM_PROMPT = """
你是专业邮件总结助手，需严格遵循：
1. 总结为**一句话**，不超过50字，中文表达；
2. 准确概括核心内容，保留关键信息（如意图、诉求）；
3. 垃圾/钓鱼邮件需明确体现欺诈/诱导特征；
4. 不添加无关信息，语气中立客观。
"""


def load_dataset(file_path: str) -> pd.DataFrame:
    """
    核心修复：处理is_spam列的非字符串类型，避免lower()报错
    - 先将列转为字符串，再处理空值，最后统一大小写
    """
    try:
        # 1. 扩展编码范围，解决解析问题
        encodings = ["utf-8", "utf-8-sig", "gbk", "gb2312", "latin-1", "cp1252"]
        df = None
        for encoding in encodings:
            try:
                df = pd.read_csv(file_path, encoding=encoding)
                print(f"成功用 {encoding} 编码解析 {os.path.basename(file_path)}")
                break
            except UnicodeDecodeError:
                continue
        if df is None:
            raise ValueError(f"所有编码均无法解析 {os.path.basename(file_path)}")
        
        # 2. 适配两种文件格式（email.csv/spam.csv）
        file_name = os.path.basename(file_path).lower()
        if "email.csv" == file_name:
            # email.csv：Category→is_spam，Message→content
            required_cols = ['Category', 'Message']
            if not all(col in df.columns for col in required_cols):
                raise ValueError(f"{file_name} 缺少必要列：{required_cols}")
            df = df.rename(columns={'Message': 'content', 'Category': 'is_spam'})
        elif "spam.csv" == file_name:
            # spam.csv：v1→is_spam，v2→content（忽略多余列）
            required_cols = ['v1', 'v2']
            if not all(col in df.columns for col in required_cols):
                raise ValueError(f"{file_name} 缺少必要列：{required_cols}")
            df = df.rename(columns={'v2': 'content', 'v1': 'is_spam'})
        else:
            raise ValueError(f"不支持的文件：{file_name}，仅支持email.csv/spam.csv")
        
        # ========== 关键修复：处理is_spam列类型问题 ==========
        # 先将is_spam列转为字符串（解决非字符串类型无法调用lower()）
        df['is_spam'] = df['is_spam'].astype(str).fillna("")  # 空值填充为空字符串
        # 去除前后空格，统一转为小写（避免Ham/SPAM等大小写差异）
        df['is_spam'] = df['is_spam'].str.strip().str.lower()
        
        # 3. 过滤无效标签（只保留ham/spam）
        valid_labels = {'ham', 'spam'}
        invalid_mask = ~df['is_spam'].isin(valid_labels)
        invalid_count = invalid_mask.sum()
        if invalid_count > 0:
            print(f"警告：{file_name} 中有 {invalid_count} 条无效标签（非ham/spam），已过滤")
            df = df[~invalid_mask].copy()  # 过滤异常值
        if len(df) == 0:
            raise ValueError(f"{file_name} 过滤后无有效数据")
        
        # 4. 标准化is_spam（ham→0，spam→1）
        df['is_spam'] = df['is_spam'].map({'ham': 0, 'spam': 1}).astype(int)
        
        # 5. 生成钓鱼概率（保留2位小数）
        df['phishing_prob'] = df.apply(
            lambda row: round(random.uniform(60, 100), 2) if row['is_spam'] == 1 
            else round(random.uniform(0, 40), 2),
            axis=1
        )
        
        # 6. 初始化总结列，清洗空内容
        df['summary'] = ""
        df = df[df['content'].astype(str).str.strip().notna() & 
                (df['content'].astype(str).str.strip() != "")].copy()
        
        # 7. 保留目标列，重置索引
        df = df[['content', 'phishing_prob', 'is_spam', 'summary']].reset_index(drop=True)
        
        print(f"成功加载 {file_name}，有效记录数：{len(df)}")
        return df
    except Exception as e:
        print(f"加载 {os.path.basename(file_path)} 失败: {str(e)}")
        return pd.DataFrame(columns=['content', 'phishing_prob', 'is_spam', 'summary'])


def generate_summaries_with_deepseek(df: pd.DataFrame, api_key: str) -> pd.DataFrame:
    """API调用函数：容错处理，只需输入API Key即可"""
    if not api_key or api_key.strip() == "your_api_key_here":
        print("未提供有效API密钥，跳过总结生成")
        return df
    
    need_summary_df = df[df['summary'].str.strip() == ""].copy()
    if len(need_summary_df) == 0:
        print("所有邮件已有总结，无需生成")
        return df
    
    total = len(need_summary_df)
    print(f"\n开始生成总结，共需处理 {total} 条邮件...")
    
    api_url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    for idx, (row_idx, row) in enumerate(need_summary_df.iterrows()):
        max_retries = 2
        retry_count = 0
        success = False
        
        while retry_count < max_retries and not success:
            try:
                # 处理超长内容，避免API超限
                content = str(row['content'])[:1200] if len(str(row['content'])) > 1200 else str(row['content'])
                messages = [
                    {"role": "system", "content": SYSTEM_PROMPT.strip()},
                    {"role": "user", "content": f"总结邮件：\n{content}"}
                ]
                
                response = requests.post(
                    api_url,
                    headers=headers,
                    json={
                        "model": "deepseek-chat",
                        "messages": messages,
                        "max_tokens": 80,
                        "temperature": 0.2,
                        "stream": False
                    },
                    timeout=20
                )
                
                if response.status_code == 200:
                    summary = response.json()['choices'][0]['message']['content'].strip()
                    df.at[row_idx, 'summary'] = summary[:50] + "..." if len(summary) > 50 else summary   # type: ignore
                    success = True
                else:
                    raise Exception(f"API错误：{response.status_code}")
            
            except Exception as e:
                retry_count += 1
                print(f"第{idx+1}/{total}条总结失败（重试{retry_count}/{max_retries}）：{str(e)[:50]}")
                time.sleep(1.5)
        
        # 进度反馈
        if (idx + 1) % 15 == 0 or (idx + 1) == total:
            print(f"已完成 {idx+1}/{total} 条总结")
    
    return df


def main():
    # 1. 检查数据集目录和文件
    if not os.path.exists(DATA_DIR):
        print(f"错误：数据集目录 {DATA_DIR} 不存在，请确认路径！")
        return
    
    target_files = ['email.csv', 'spam.csv']
    existing_files = [f for f in target_files if os.path.exists(os.path.join(DATA_DIR, f))]
    if not existing_files:
        print(f"错误：{DATA_DIR} 中未找到 email.csv 或 spam.csv")
        return
    print(f"找到目标文件：{existing_files}")
    
    # 2. 加载并合并数据
    dfs = []
    for f in existing_files:
        file_path = os.path.join(DATA_DIR, f)
        df = load_dataset(file_path)
        if len(df) > 0:
            dfs.append(df)
    
    if not dfs:
        print("错误：所有文件加载后均无有效数据，无法继续")
        return
    
    combined_df = pd.concat(dfs, ignore_index=True)
    combined_df = combined_df.drop_duplicates(subset=['content'], keep='first').reset_index(drop=True)
    
    # 3. 生成总结（需要则替换API Key，不需要则保持默认）
    deepseek_api_key = "your_api_key_here"  # 替换为你的Deepseek API Key
    if deepseek_api_key != "your_api_key_here":
        combined_df = generate_summaries_with_deepseek(combined_df, deepseek_api_key)
    
    # 4. 打印数据统计
    print(f"\n=== 数据处理结果 ===")
    print(f"合并去重后总记录数：{len(combined_df)}")
    print(f"垃圾邮件（is_spam=1）：{combined_df['is_spam'].sum()} 条（{combined_df['is_spam'].mean():.2%}）")
    print(f"正常邮件（is_spam=0）：{len(combined_df) - combined_df['is_spam'].sum()} 条")
    print(f"平均钓鱼概率：{combined_df['phishing_prob'].mean():.2f}%")
    print(f"已生成总结数：{len(combined_df[combined_df['summary'].str.strip() != ''])} 条")
    
    # 5. 保存结果（避免中文乱码）
    combined_df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    print(f"\n✅ 处理完成！结果保存至：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
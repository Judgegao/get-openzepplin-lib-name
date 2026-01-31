#!/usr/bin/env python
"""
将contract_names.txt中的合约名提取为集合形式
"""

def extract_contract_names():
    # 存储所有合约名的集合
    contract_names = set()
    
    # 读取contract_names.txt文件
    with open('contract_names.txt', 'r', encoding='utf-8') as f:
        for line in f:
            # 分割行，获取合约名
            parts = line.strip().split(': ')
            if len(parts) == 2:
                contract_name = parts[1]
                contract_names.add(contract_name)
    
    return contract_names

def write_set_to_file(contract_names):
    # 按字母顺序排序合约名
    sorted_names = sorted(contract_names)
    
    # 将集合写入文件
    with open('contract_names_set.txt', 'w', encoding='utf-8') as f:
        f.write('{\n')
        for name in sorted_names:
            f.write(f'    "{name}",\n')
        f.write('}\n')

# def main():
#     print("开始提取合约名...")
#     contract_names = extract_contract_names()
#     write_set_to_file(contract_names)
#     print(f"提取完成，共有 {len(contract_names)} 个不同的合约名")
#     print("结果已保存到 contract_names_set.txt")

# if __name__ == "__main__":
#     main()

import os
from pathlib import Path
import sys
import argparse
import json



from sgp.sgp_parser import parse
from sgp.sgp_visitor import SGPVisitorOptions
from format_name_to_set import extract_contract_names, write_set_to_file

def load_config():
    config_path = Path("config.json")
    if not config_path.exists():
        return {"excluded_dirs": ["token", "governance", "vendor"]}
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_contract_names():
    # 基础路径
    base_path = Path("openzeppelin-contracts/contracts")
    
    # 存储结果的字典
    contract_names = {}
    
    # 用于统计的计数器
    sol_file_count = 0
    
    print("\n开始查找 .sol 文件...")
    print("-" * 50)
    
    # 要排除的文件夹名称
    config = load_config()
    excluded_dirs = config.get("excluded_dirs", [])
    
    # 遍历所有文件夹
    for root, dirs, files in os.walk(base_path):
        # 从 dirs 列表中移除要排除的文件夹
        # 这样做可以阻止 os.walk 进入这些文件夹
        dirs[:] = [d for d in dirs if d not in excluded_dirs]
            
        for file in files:
            if file.endswith('.sol'):
                sol_file_count += 1
                file_path = Path(root) / file
                relative_path = str(file_path.relative_to(base_path))
                print(f"找到合约文件: {relative_path}")
                
                try:
                    # 读取合约文件内容
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # 创建解析选项
                    options = SGPVisitorOptions(
                        tokens=False,    # 是否包含词法单元信息
                        tolerant=True,   # 是否容忍非关键错误
                        range=True,      # 是否包含节点范围信息
                        loc=True         # 是否包含位置信息
                    )
                    
                    # 使用 SGP 解析合约
                    ast = parse(content, options=options)
                    
                    # 获取合约名称
                    if ast and hasattr(ast, 'children'):
                        for node in ast.children:
                            if node.type == 'ContractDefinition':
                                contract_name = node.name
                                contract_names[relative_path] = contract_name
                                print(f"  └─ 合约名称: {contract_name}")
                            
                except Exception as e:
                    print(f"  └─ 处理出错: {str(e)}")
                    import traceback
                    print(traceback.format_exc())
    
    print("-" * 50)
    print(f"共找到 {sol_file_count} 个 .sol 文件 (已排除指定文件夹)")
    return contract_names

def save_results(contract_names):
    # 将结果保存到文件
    with open('contract_names.txt', 'w', encoding='utf-8') as f:
        # 按文件路径排序
        for file_path in sorted(contract_names.keys()):
            contract_name = contract_names[file_path]
            f.write(f"{file_path}: {contract_name}\n")


def clone_openzeppelin_contracts(version: str | None = None):
    # 克隆 openzeppelin-contracts 仓库，可选指定版本
    if version:
        os.system(
            "git clone --branch "
            + version
            + " --single-branch https://github.com/OpenZeppelin/openzeppelin-contracts.git"
        )
    else:
        os.system("git clone https://github.com/OpenZeppelin/openzeppelin-contracts.git")


def parse_args():
    parser = argparse.ArgumentParser(description="解析 OpenZeppelin 合约名")
    parser.add_argument(
        "--version",
        help="指定 OpenZeppelin 版本或 tag（不传则默认最新）",
    )
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_args()
    clone_openzeppelin_contracts(args.version)
    print("开始解析智能合约...")
    contract_names = get_contract_names()
    save_results(contract_names)
    print(f"\n解析完成，共找到 {len(contract_names)} 个合约")
    print("结果已保存到 contract_names.txt")
    # 提取合约名
    contract_names_set = extract_contract_names()
    write_set_to_file(contract_names_set)
    print(f"提取完成，共有 {len(contract_names_set)} 个不同的合约名")
    print("结果已保存到 contract_names_set.txt")
    # 删除克隆的仓库
    print("删除克隆的仓库")
    os.system("rm -rf openzeppelin-contracts")
    print("删除完成")

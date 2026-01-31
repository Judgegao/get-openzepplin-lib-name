#!/usr/bin/env python
"""
SGP (Solidity Grammar Parser) 使用示例

这个脚本展示了如何使用SGP库解析Solidity源代码，
并访问和遍历生成的AST（抽象语法树）
"""

from sgp.sgp_parser import parse, SGPVisitorOptions
import simplejson
import os
import sys
from pprint import pprint

# 定义一个函数用于解析Solidity文件
def parse_solidity_file(file_path, dump_json=True, dump_path="./out"):
    """
    解析Solidity文件并返回其AST
    
    参数:
    file_path (str): Solidity文件的路径
    dump_json (bool): 是否将AST保存为JSON文件
    dump_path (str): 保存JSON文件的路径
    
    返回:
    SourceUnit: Solidity源代码的AST根节点
    """
    try:
        # 读取Solidity文件内容
        with open(file_path, 'r') as f:
            solidity_code = f.read()
        
        # 创建解析选项
        options = SGPVisitorOptions(
            tokens=False,    # 是否包含词法单元信息
            tolerant=True,   # 是否容忍非关键错误
            range=True,      # 是否包含节点范围信息
            loc=True         # 是否包含位置信息
        )
        
        # 解析代码并获取AST
        ast = parse(
            input_string=solidity_code,
            options=options,
            dump_json=dump_json,
            dump_path=dump_path
        )
        
        return ast
    except Exception as e:
        print(f"解析错误: {e}")
        import traceback
        traceback.print_exc()
        return None

# 定义一个递归函数用于打印AST节点
def print_ast_node(node, indent=0, max_depth=None):
    """
    递归打印AST节点及其子节点
    
    参数:
    node: AST节点
    indent (int): 缩进级别
    max_depth (int): 最大递归深度，为None表示无限制
    """
    if max_depth is not None and indent > max_depth:
        return
    
    # 打印当前节点类型和名称（如果有）
    indent_str = "  " * indent
    if hasattr(node, 'type'):
        node_info = f"{node.type}"
        if hasattr(node, 'name') and node.name:
            node_info += f" (name: {node.name})"
        print(f"{indent_str}{node_info}")
    else:
        print(f"{indent_str}{type(node)}")
    
    # 递归打印子节点
    if hasattr(node, 'children') and node.children:
        for child in node.children:
            print_ast_node(child, indent + 1, max_depth)

# 打印对象的所有属性
def print_object_attributes(obj, indent=0):
    """打印对象的所有非私有属性"""
    indent_str = "  " * indent
    print(f"{indent_str}对象属性:")
    for attr in dir(obj):
        if not attr.startswith('_'):
            print(f"{indent_str}  {attr}")

# 定义一个函数用于提取合约信息
def extract_contract_info(ast):
    """
    从AST中提取合约的主要信息
    
    参数:
    ast: Solidity AST根节点
    
    返回:
    dict: 包含合约信息的字典
    """
    contracts = []
    
    if not hasattr(ast, 'children'):
        return {"contracts": contracts}
    
    for node in ast.children:
        if node.type == 'ContractDefinition':
            contract_info = {
                "name": node.name,
                "kind": node.kind,
                "functions": [],
                "state_variables": [],
                "events": []
            }
            
            # 遍历合约的子节点
            for child in node.children:
                # 提取状态变量
                if child.type == 'StateVariableDeclaration':
                    for var in child.variables:
                        if var.type == 'StateVariableDeclarationVariable':
                            # 尝试获取类型信息
                            try:
                                if hasattr(var, 'type_name'):
                                    type_attr = 'type_name'
                                elif hasattr(var, 'typeName'):
                                    type_attr = 'typeName'
                                else:
                                    # 如果都没有，尝试检查可用的属性
                                    print("状态变量没有类型名称属性，可用属性:")
                                    print_object_attributes(var)
                                    continue
                                
                                type_node = getattr(var, type_attr)
                                type_name = type_node.name if hasattr(type_node, 'name') else type_node.type
                                
                                var_info = {
                                    "name": var.name,
                                    "type": type_name,
                                    "visibility": var.visibility
                                }
                                contract_info["state_variables"].append(var_info)
                            except Exception as e:
                                print(f"处理状态变量时出错: {e}")
                                print_object_attributes(var)
                
                # 提取函数
                elif child.type == 'FunctionDefinition':
                    try:
                        # 构造函数没有名称
                        func_name = child.name if hasattr(child, 'name') and child.name else "constructor"
                        func_info = {
                            "name": func_name,
                            "visibility": child.visibility if hasattr(child, 'visibility') else "unknown",
                            "is_constructor": child.isConstructor if hasattr(child, 'isConstructor') else False,
                            "parameters": [],
                            "return_parameters": []
                        }
                        
                        # 提取参数
                        if hasattr(child, 'parameters') and child.parameters:
                            for param in child.parameters:
                                if param:
                                    try:
                                        # 查找类型属性
                                        if hasattr(param, 'type_name'):
                                            type_attr = 'type_name'
                                        elif hasattr(param, 'typeName'):
                                            type_attr = 'typeName'
                                        else:
                                            print("参数没有类型名称属性:")
                                            print_object_attributes(param)
                                            continue
                                        
                                        type_node = getattr(param, type_attr)
                                        param_type = type_node.name if hasattr(type_node, 'name') else type_node.type
                                        
                                        param_info = {
                                            "name": param.name,
                                            "type": param_type
                                        }
                                        func_info["parameters"].append(param_info)
                                    except Exception as e:
                                        print(f"处理函数参数时出错: {e}")
                        
                        # 提取返回参数
                        ret_params_attr = 'returnParameters'
                        if not hasattr(child, ret_params_attr):
                            ret_params_attr = 'return_parameters'
                        
                        if hasattr(child, ret_params_attr) and getattr(child, ret_params_attr):
                            for ret_param in getattr(child, ret_params_attr):
                                if ret_param:
                                    try:
                                        # 查找类型属性
                                        if hasattr(ret_param, 'type_name'):
                                            type_attr = 'type_name'
                                        elif hasattr(ret_param, 'typeName'):
                                            type_attr = 'typeName'
                                        else:
                                            continue
                                        
                                        type_node = getattr(ret_param, type_attr)
                                        ret_type = type_node.name if hasattr(type_node, 'name') else type_node.type
                                        
                                        ret_info = {
                                            "name": ret_param.name if hasattr(ret_param, 'name') else "",
                                            "type": ret_type
                                        }
                                        func_info["return_parameters"].append(ret_info)
                                    except Exception as e:
                                        print(f"处理返回参数时出错: {e}")
                        
                        contract_info["functions"].append(func_info)
                    except Exception as e:
                        print(f"处理函数时出错: {e}")
                
                # 提取事件
                elif child.type == 'EventDefinition':
                    try:
                        event_info = {
                            "name": child.name,
                            "parameters": []
                        }
                        
                        if hasattr(child, 'parameters') and child.parameters:
                            for param in child.parameters:
                                if param:
                                    try:
                                        # 查找类型属性
                                        if hasattr(param, 'type_name'):
                                            type_attr = 'type_name'
                                        elif hasattr(param, 'typeName'):
                                            type_attr = 'typeName'
                                        else:
                                            continue
                                        
                                        type_node = getattr(param, type_attr)
                                        param_type = type_node.name if hasattr(type_node, 'name') else type_node.type
                                        
                                        indexed_attr = 'isIndexed' if hasattr(param, 'isIndexed') else 'is_indexed'
                                        is_indexed = getattr(param, indexed_attr) if hasattr(param, indexed_attr) else False
                                        
                                        param_info = {
                                            "name": param.name,
                                            "type": param_type,
                                            "indexed": is_indexed
                                        }
                                        event_info["parameters"].append(param_info)
                                    except Exception as e:
                                        print(f"处理事件参数时出错: {e}")
                        
                        contract_info["events"].append(event_info)
                    except Exception as e:
                        print(f"处理事件时出错: {e}")
            
            contracts.append(contract_info)
    
    return {"contracts": contracts}

def main():
    # 设置命令行参数
    if len(sys.argv) < 2:
        print("用法: python sgp_example.py <solidity_file_path>")
        print("使用示例合约...")
        file_path = "example.sol"
    else:
        file_path = sys.argv[1]
    
    # 确保文件存在
    if not os.path.exists(file_path):
        print(f"错误: 文件 '{file_path}' 不存在")
        return
    
    # 解析Solidity文件
    print(f"解析文件: {file_path}")
    ast = parse_solidity_file(file_path)
    
    if ast:
        print("\n1. AST的基本信息:")
        print(f"类型: {type(ast)}")
        print(f"节点类型: {ast.type}")
        
        print("\n2. AST结构概览 (仅显示前3层):")
        print_ast_node(ast, max_depth=2)
        
        print("\n3. 合约详细信息:")
        contract_info = extract_contract_info(ast)
        for i, contract in enumerate(contract_info["contracts"]):
            print(f"\n合约 {i+1}: {contract['name']} ({contract['kind']})")
            
            print("\n  状态变量:")
            for var in contract["state_variables"]:
                print(f"    {var['type']} {var['name']} ({var['visibility']})")
            
            print("\n  事件:")
            for event in contract["events"]:
                params = ", ".join([f"{'indexed ' if p['indexed'] else ''}{p['type']} {p['name']}" for p in event["parameters"]])
                print(f"    {event['name']}({params})")
            
            print("\n  函数:")
            for func in contract["functions"]:
                params = ", ".join([f"{p['type']} {p['name']}" for p in func["parameters"]])
                returns = ", ".join([f"{p['type']} {p['name']}" for p in func["return_parameters"]])
                constructor = "(构造函数)" if func["is_constructor"] else ""
                print(f"    {func['name']}({params}){' returns ('+returns+')' if returns else ''} {func['visibility']} {constructor}")
        
        print("\n4. JSON输出:")
        print("  AST已保存到 ./out/ast.json")

if __name__ == "__main__":
    main() 
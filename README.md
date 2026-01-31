# get-openzepplin-lib-name

最简使用说明

## 依赖安装

```bash
pip install -r requirements.txt
```

## 运行

默认克隆最新版本并解析：

```bash
python main.py
```

指定版本（tag）：

```bash
python main.py --version v5.0.0
```

## 输出

- `contract_names.txt`：每个合约文件对应的合约名
- `contract_names_set.txt`：去重后的合约名集合

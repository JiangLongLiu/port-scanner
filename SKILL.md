---
name: port-scanner
description: 通用远程主机端口检测工具，支持 Debian/CentOS/Ubuntu/Windows，自动搜索 password.csv 凭据文件。触发词：端口检测、扫描端口、检查端口、port scan、端口占用。
---

# port-scanner：通用远程主机端口检测

## 概述

通过 SSH 连接远程主机，自动检测操作系统类型并扫描指定端口的占用情况。支持多种 Linux 发行版和 Windows 系统。

## 功能特性

- ✅ **多系统支持**: Debian、CentOS、Ubuntu、Alpine、Windows
- ✅ **自动 OS 检测**: 根据远程系统选择合适的检测命令
- ✅ **智能 CSV 搜索**: 自动在项目目录下搜索凭据文件
- ✅ **多主机支持**: 支持批量检测或多选
- ✅ **灵活配置**: 自定义端口列表、JSON 输出

## 使用方法

### 基本用法

```bash
# 使用脚本直接运行
python scripts/port_scanner.py -c <csv_path>

# 自动搜索 CSV 文件
python scripts/port_scanner.py

# 指定搜索路径
python scripts/port_scanner.py --search ./docs
```

### 命令行参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `-c, --csv` | CSV 文件路径 | `-c ./password.csv` |
| `-p, --ports` | 自定义端口列表 | `-p 80,443,3306,5432` |
| `-a, --all` | 显示所有监听端口 | `-a` |
| `--search` | 搜索 CSV 的路径 | `--search ./docs` |
| `--json` | JSON 格式输出 | `--json` |
| `--host` | 直接指定主机 IP | `--host 192.168.1.100` |
| `--user` | SSH 用户名 | `--user admin` |
| `--password` | SSH 密码 | `--password mypass` |
| `--ssh-port` | SSH 端口 | `--ssh-port 2222` |

### 使用示例

#### 示例 1: 使用 CSV 文件检测

```bash
python scripts/port_scanner.py -c ./docs/password.csv
```

**输出：**
```
找到 CSV 文件: ./docs/password.csv

发现 2 台主机:
  [1] 192.168.1.100
  [2] 192.168.1.101
  [A] 全部检测

请选择 (输入编号或 A): A

============================================================
主机: 192.168.1.100  系统: debian
============================================================

端口       状态       说明
----------------------------------------
80         已占用     HTTP
443        已占用     HTTPS
3000       可用       Node.js/开发服务器
5432       可用       PostgreSQL
8080       已占用     HTTP备用

可用端口: [3000, 5432]
```

#### 示例 2: 直接指定主机

```bash
python scripts/port_scanner.py --host 192.168.1.100 --user root --password mypass
```

#### 示例 3: 自定义端口

```bash
python scripts/port_scanner.py -c password.csv -p 3306,5432,6379,27017
```

#### 示例 4: JSON 输出（用于脚本集成）

```bash
python scripts/port_scanner.py -c password.csv --json
```

## CSV 文件格式

支持多种列名格式，自动识别：

```csv
IP地址,用户名,密码,SSH端口
192.168.1.100,root,password123,22
192.168.1.101,admin,secret,22
```

也支持英文列名：

```csv
host,username,password,port
192.168.1.100,root,password123,22
```

**支持的列名映射：**

| 字段 | 支持的列名 |
|------|-----------|
| 主机 | IP地址, host, ip, hostname, 主机 |
| 用户名 | 用户名, username, user, 用户 |
| 密码 | 密码, password, pass, pwd |
| SSH端口 | SSH端口, port, ssh_port, sshport, 端口 |

## 操作系统支持

| 系统 | 检测命令 | 备注 |
|------|---------|------|
| Debian/Ubuntu | `ss -tlnp` / `netstat -tlnp` | 优先使用 ss |
| CentOS/RHEL/Rocky | `ss -tlnp` / `netstat -tlnp` | 优先使用 ss |
| Alpine | `ss -tlnp` | 轻量级系统 |
| Windows | `netstat -an \| findstr LISTENING` | CMD 命令 |

## 工作流

### 自动模式（推荐）

1. 脚本在当前目录及常见子目录搜索 CSV 文件
2. 找到多个文件时提示用户选择
3. 加载凭据并显示主机列表
4. 用户选择全部或单个主机
5. 自动检测 OS 并执行端口扫描
6. 显示结果和可用端口

### 指定模式

1. 使用 `-c` 参数指定 CSV 文件
2. 或使用 `--host` 直接指定主机
3. 脚本执行检测并输出结果

## 依赖要求

```bash
pip install paramiko
```

## 最佳实践

1. **CSV 文件管理**: 将 password.csv 放在项目 docs 目录下
2. **敏感文件保护**: CSV 文件应加入 .gitignore
3. **批量检测**: 使用全部检测模式获取整体端口使用情况
4. **脚本集成**: 使用 `--json` 参数获取结构化输出

## 故障排除

### 问题：连接超时

**解决方案：** 检查网络连接和 SSH 端口是否正确

```bash
python scripts/port_scanner.py --host <ip> --ssh-port <port>
```

### 问题：认证失败

**解决方案：** 确认用户名和密码正确

```bash
python scripts/port_scanner.py --host <ip> --user <user> --password <pass>
```

### 问题：找不到 CSV 文件

**解决方案：** 使用 `-c` 参数指定完整路径，或使用 `--search` 指定搜索目录

```bash
python scripts/port_scanner.py -c /full/path/to/password.csv
```

## 文件结构

```
port-scanner/
├── SKILL.md              # 主文档
├── README.md             # 英文文档
├── README_zh.md          # 中文文档
├── LICENSE               # MIT 许可证
├── .gitignore            # Git 忽略规则
└── scripts/
    └── port_scanner.py   # 主脚本
```

# port-scanner

[[English](README.md)] [[中文](README_zh.md)]

通用远程主机端口检测工具，支持自动操作系统检测和凭据文件发现。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 概述

基于 Python 的端口扫描器，通过 SSH 连接远程主机检测端口可用性。支持多种 Linux 发行版（Debian、CentOS、Ubuntu、Alpine）和 Windows 系统，自动检测操作系统类型。

## 功能特性

- ✅ **多系统支持**: Debian、CentOS、Ubuntu、Alpine、Windows
- ✅ **自动 OS 检测**: 根据远程系统选择合适的检测命令
- ✅ **智能 CSV 搜索**: 自动在项目目录下搜索凭据文件
- ✅ **多主机支持**: 批量检测或选择性扫描
- ✅ **灵活输出**: 表格视图或 JSON 格式

## 快速开始

### 环境要求

```bash
pip install paramiko
```

### 使用方法

```bash
# 自动搜索 CSV 文件
python scripts/port_scanner.py

# 指定 CSV 文件
python scripts/port_scanner.py -c ./password.csv

# 直接指定主机
python scripts/port_scanner.py --host 192.168.1.100 --user root --password mypass

# 自定义端口列表
python scripts/port_scanner.py -c password.csv -p 3306,5432,6379

# JSON 输出
python scripts/port_scanner.py -c password.csv --json
```

## 使用示例

### 示例 1: 使用 CSV 自动检测

```bash
python scripts/port_scanner.py -c ./docs/password.csv
```

**输出：**
```
============================================================
主机: 192.168.1.100  系统: debian
============================================================

端口       状态       说明
----------------------------------------
80         已占用     HTTP
443        已占用     HTTPS
5432       可用       PostgreSQL
8080       已占用     HTTP备用

可用端口: [5432]
```

### 示例 2: 直接指定主机

```bash
python scripts/port_scanner.py --host 192.168.1.100 --user admin --password secret
```

## CSV 文件格式

```csv
IP地址,用户名,密码,SSH端口
192.168.1.100,root,password123,22
192.168.1.101,admin,secret,22
```

支持的列名：
- 主机: `IP地址`、`host`、`ip`、`hostname`
- 用户名: `用户名`、`username`、`user`
- 密码: `密码`、`password`、`pass`
- SSH端口: `SSH端口`、`port`、`ssh_port`

## 命令行参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `-c, --csv` | CSV 文件路径 | `-c ./password.csv` |
| `-p, --ports` | 自定义端口列表 | `-p 80,443,3306` |
| `-a, --all` | 显示所有监听端口 | `-a` |
| `--search` | 搜索 CSV 的路径 | `--search ./docs` |
| `--json` | JSON 格式输出 | `--json` |
| `--host` | 直接指定主机 IP | `--host 192.168.1.100` |
| `--user` | SSH 用户名 | `--user admin` |
| `--password` | SSH 密码 | `--password mypass` |
| `--ssh-port` | SSH 端口 | `--ssh-port 2222` |

## 操作系统支持

| 系统 | 检测命令 |
|------|---------|
| Debian/Ubuntu | `ss -tlnp` / `netstat -tlnp` |
| CentOS/RHEL/Rocky | `ss -tlnp` / `netstat -tlnp` |
| Alpine | `ss -tlnp` |
| Windows | `netstat -an \| findstr LISTENING` |

## 最佳实践

1. 将 `password.csv` 放在项目的 `docs` 目录下
2. 将 CSV 文件加入 `.gitignore` 保护敏感信息
3. 使用 `--json` 参数进行脚本集成
4. 使用批量模式进行基础设施审计

## 许可证

MIT License

## 反馈

如需反馈：
- Fork 仓库后提交 Pull Request
- 通过 GitHub 主页联系

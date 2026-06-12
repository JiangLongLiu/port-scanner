# port-scanner

[[English](README.md)] [[中文](README_zh.md)]

Universal remote host port scanning tool with automatic OS detection and credential file discovery.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Overview

A Python-based port scanner that connects to remote hosts via SSH and detects port availability. Supports multiple Linux distributions (Debian, CentOS, Ubuntu, Alpine) and Windows systems with automatic OS detection.

## Features

- ✅ **Multi-OS Support**: Debian, CentOS, Ubuntu, Alpine, Windows
- ✅ **Auto OS Detection**: Selects appropriate commands based on remote system
- ✅ **Smart CSV Search**: Automatically finds credential files in project directory
- ✅ **Multi-Host Support**: Batch detection or selective scanning
- ✅ **Flexible Output**: Table view or JSON format for scripting

## Quick Start

### Prerequisites

```bash
pip install paramiko
```

### Usage

```bash
# Auto-search for CSV files
python scripts/port_scanner.py

# Specify CSV file
python scripts/port_scanner.py -c ./password.csv

# Direct host specification
python scripts/port_scanner.py --host 192.168.1.100 --user root --password mypass

# Custom port list
python scripts/port_scanner.py -c password.csv -p 3306,5432,6379

# JSON output
python scripts/port_scanner.py -c password.csv --json
```

## Examples

### Example 1: Auto-detect with CSV

```bash
python scripts/port_scanner.py -c ./docs/password.csv
```

**Output:**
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

### Example 2: Direct Host

```bash
python scripts/port_scanner.py --host 192.168.1.100 --user admin --password secret
```

## CSV Format

```csv
IP地址,用户名,密码,SSH端口
192.168.1.100,root,password123,22
192.168.1.101,admin,secret,22
```

Supported column names:
- Host: `IP地址`, `host`, `ip`, `hostname`
- Username: `用户名`, `username`, `user`
- Password: `密码`, `password`, `pass`
- SSH Port: `SSH端口`, `port`, `ssh_port`

## Command Line Options

| Option | Description | Example |
|--------|-------------|---------|
| `-c, --csv` | CSV file path | `-c ./password.csv` |
| `-p, --ports` | Custom port list | `-p 80,443,3306` |
| `-a, --all` | Show all listening ports | `-a` |
| `--search` | Search path for CSV | `--search ./docs` |
| `--json` | JSON output | `--json` |
| `--host` | Direct host IP | `--host 192.168.1.100` |
| `--user` | SSH username | `--user admin` |
| `--password` | SSH password | `--password mypass` |
| `--ssh-port` | SSH port | `--ssh-port 2222` |

## OS Support

| OS | Detection Command |
|----|------------------|
| Debian/Ubuntu | `ss -tlnp` / `netstat -tlnp` |
| CentOS/RHEL/Rocky | `ss -tlnp` / `netstat -tlnp` |
| Alpine | `ss -tlnp` |
| Windows | `netstat -an \| findstr LISTENING` |

## Best Practices

1. Store `password.csv` in your project's `docs` directory
2. Add CSV files to `.gitignore` for security
3. Use `--json` for script integration
4. Use batch mode for infrastructure audits

## License

MIT License

## Feedback

For bug reports or feature requests:
- Fork the repo and send a Pull Request
- Contact via GitHub profile

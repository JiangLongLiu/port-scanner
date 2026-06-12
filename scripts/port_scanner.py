#!/usr/bin/env python3
"""
通用端口检测脚本
支持 Debian/CentOS/Ubuntu/Windows 主机，自动检测操作系统并选择合适的端口检测命令
"""
import csv
import sys
import os
import argparse
import json
from pathlib import Path

try:
    import paramiko
except ImportError:
    print("请安装 paramiko: pip install paramiko")
    sys.exit(1)


# 默认检测的端口列表
DEFAULT_PORTS = [80, 443, 3000, 3306, 5432, 6379, 8080, 8443, 13000, 15432, 18080, 28080]

# CSV 文件可能的列名映射
CSV_COLUMN_MAPPINGS = {
    "host": ["IP地址", "host", "ip", "hostname", "主机"],
    "username": ["用户名", "username", "user", "用户"],
    "password": ["密码", "password", "pass", "pwd"],
    "port": ["SSH端口", "port", "ssh_port", "sshport", "端口"],
}


def find_csv_files(search_path="."):
    """在指定路径下搜索 password.csv 文件"""
    csv_files = []
    search_path = Path(search_path).resolve()

    # 常见的 CSV 文件名
    csv_names = ["password.csv", "credentials.csv", "hosts.csv", "servers.csv"]

    # 搜索当前目录及子目录
    for name in csv_names:
        for file in search_path.rglob(name):
            if file.is_file():
                csv_files.append(str(file))

    # 如果没找到，扩大搜索范围到常见的部署目录
    if not csv_files:
        common_dirs = ["docs", "deploy", "config", "scripts", "tools"]
        for d in common_dirs:
            dir_path = search_path / d
            if dir_path.exists():
                for name in csv_names:
                    for file in dir_path.rglob(name):
                        if file.is_file():
                            csv_files.append(str(file))

    return csv_files


def load_credentials(csv_path):
    """从 CSV 文件加载主机凭据"""
    credentials = []

    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames

        # 自动映射列名
        col_map = {}
        for key, possible_names in CSV_COLUMN_MAPPINGS.items():
            for name in possible_names:
                if name in headers:
                    col_map[key] = name
                    break

        if "host" not in col_map:
            print(f"[ERROR] CSV 文件缺少主机列 (IP地址/host/ip)")
            return []

        for row in reader:
            try:
                cred = {
                    "host": row[col_map["host"]].strip(),
                    "username": row.get(col_map.get("username", ""), "root").strip(),
                    "password": row.get(col_map.get("password", ""), "").strip(),
                    "port": int(row.get(col_map.get("port", ""), "22").strip()),
                }
                credentials.append(cred)
            except (ValueError, KeyError) as e:
                print(f"[WARN] 跳过无效行: {e}")

    return credentials


def detect_os(client):
    """检测远程主机操作系统"""
    commands = [
        ("cat /etc/os-release 2>/dev/null | grep ^ID= | cut -d= -f2", "linux"),
        ("uname -s", "unix"),
    ]

    for cmd, os_type in commands:
        stdin, stdout, stderr = client.exec_command(cmd)
        output = stdout.read().decode().strip().lower()

        if output:
            # 识别具体发行版
            if "debian" in output or "ubuntu" in output or "linuxmint" in output:
                return "debian"
            elif "centos" in output or "rhel" in output or "fedora" in output or "rocky" in output:
                return "centos"
            elif "alpine" in output:
                return "alpine"
            elif "windows" in output or "mingw" in output:
                return "windows"
            elif os_type == "linux":
                return "linux"
            elif os_type == "unix":
                return "unix"

    # 尝试检测 Windows
    stdin, stdout, stderr = client.exec_command("ver")
    output = stdout.read().decode().strip()
    if "windows" in output.lower():
        return "windows"

    return "unknown"


def get_occupied_ports(client, os_type):
    """根据操作系统获取已占用的端口列表"""
    occupied = set()

    if os_type in ["debian", "centos", "alpine", "linux", "unix"]:
        # 尝试 ss 命令
        stdin, stdout, stderr = client.exec_command("ss -tlnp 2>/dev/null || netstat -tlnp 2>/dev/null")
        output = stdout.read().decode()

        for line in output.strip().splitlines():
            parts = line.split()
            if len(parts) >= 4:
                addr = parts[3] if "LISTEN" in line or "State" not in line else parts[3]
                if ":" in addr:
                    try:
                        port = int(addr.rsplit(":", 1)[-1])
                        occupied.add(port)
                    except ValueError:
                        continue

    elif os_type == "windows":
        # Windows 使用 netstat
        stdin, stdout, stderr = client.exec_command("netstat -an | findstr LISTENING")
        output = stdout.read().decode()

        for line in output.strip().splitlines():
            parts = line.split()
            if len(parts) >= 2:
                addr = parts[1]
                if ":" in addr:
                    try:
                        port = int(addr.rsplit(":", 1)[-1])
                        occupied.add(port)
                    except ValueError:
                        continue

    return occupied


def check_ports(cred, ports, show_all_listeners=False):
    """检测指定主机的端口状态"""
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        client.connect(
            cred["host"],
            port=cred["port"],
            username=cred["username"],
            password=cred["password"],
            timeout=15
        )
    except Exception as e:
        print(f"\n[ERROR] 连接 {cred['host']} 失败: {e}")
        return None

    # 检测操作系统
    os_type = detect_os(client)
    print(f"\n{'='*60}")
    print(f"主机: {cred['host']}  系统: {os_type}")
    print(f"{'='*60}")

    # 获取已占用端口
    occupied = get_occupied_ports(client, os_type)

    # 显示端口状态
    print(f"\n{'端口':<10} {'状态':<10} {'说明'}")
    print(f"{'-'*40}")

    available = []
    for p in ports:
        status = "已占用" if p in occupied else "可用"
        note = ""
        # 添加常见端口说明
        port_notes = {
            80: "HTTP",
            443: "HTTPS",
            3000: "Node.js/开发服务器",
            3306: "MySQL",
            5432: "PostgreSQL",
            6379: "Redis",
            8080: "HTTP备用",
            8443: "HTTPS备用",
        }
        note = port_notes.get(p, "")
        print(f"{p:<10} {status:<10} {note}")
        if p not in occupied:
            available.append(p)

    print(f"\n可用端口: {available}")

    # 显示所有监听端口
    if show_all_listeners and occupied:
        print(f"\n已监听端口列表 ({len(occupied)} 个):")
        for p in sorted(occupied):
            print(f"  {p}")

    client.close()
    return {"host": cred["host"], "os": os_type, "available": available, "occupied": sorted(occupied)}


def select_hosts(credentials):
    """让用户选择要检测的主机"""
    if len(credentials) == 1:
        return credentials

    print(f"\n发现 {len(credentials)} 台主机:")
    for i, cred in enumerate(credentials, 1):
        print(f"  [{i}] {cred['host']}")

    print(f"  [A] 全部检测")

    choice = input("\n请选择 (输入编号或 A): ").strip().upper()

    if choice == "A" or choice == "ALL":
        return credentials

    try:
        idx = int(choice) - 1
        if 0 <= idx < len(credentials):
            return [credentials[idx]]
    except ValueError:
        pass

    print("[WARN] 无效选择，将检测全部主机")
    return credentials


def main():
    parser = argparse.ArgumentParser(description="通用端口检测工具")
    parser.add_argument("-c", "--csv", help="CSV 文件路径")
    parser.add_argument("-p", "--ports", help="要检测的端口列表，逗号分隔")
    parser.add_argument("-a", "--all", action="store_true", help="显示所有监听端口")
    parser.add_argument("--search", default=".", help="搜索 CSV 文件的路径")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    parser.add_argument("--host", help="直接指定主机 IP")
    parser.add_argument("--user", default="root", help="SSH 用户名")
    parser.add_argument("--password", help="SSH 密码")
    parser.add_argument("--ssh-port", type=int, default=22, help="SSH 端口")

    args = parser.parse_args()

    # 确定端口列表
    if args.ports:
        ports = [int(p.strip()) for p in args.ports.split(",")]
    else:
        ports = DEFAULT_PORTS

    # 直接指定主机模式
    if args.host:
        credentials = [{
            "host": args.host,
            "username": args.user,
            "password": args.password or "",
            "port": args.ssh_port,
        }]
    else:
        # 查找 CSV 文件
        csv_path = args.csv
        if not csv_path:
            csv_files = find_csv_files(args.search)
            if not csv_files:
                print("[ERROR] 未找到 CSV 文件，请使用 -c 参数指定路径")
                sys.exit(1)
            elif len(csv_files) == 1:
                csv_path = csv_files[0]
                print(f"找到 CSV 文件: {csv_path}")
            else:
                print(f"\n发现 {len(csv_files)} 个 CSV 文件:")
                for i, f in enumerate(csv_files, 1):
                    print(f"  [{i}] {f}")
                choice = input("\n请选择 (输入编号): ").strip()
                try:
                    idx = int(choice) - 1
                    csv_path = csv_files[idx]
                except (ValueError, IndexError):
                    print("[ERROR] 无效选择")
                    sys.exit(1)

        credentials = load_credentials(csv_path)

    if not credentials:
        print("[ERROR] 没有有效的主机凭据")
        sys.exit(1)

    # 选择主机
    selected = select_hosts(credentials)

    # 执行检测
    results = []
    for cred in selected:
        result = check_ports(cred, ports, args.all)
        if result:
            results.append(result)

    # 输出结果
    if args.json:
        print("\n" + json.dumps(results, indent=2, ensure_ascii=False))

    # 总结
    if len(results) > 1:
        print(f"\n{'='*60}")
        print("检测总结")
        print(f"{'='*60}")
        for r in results:
            print(f"  {r['host']}: 可用端口 {r['available']}")


if __name__ == "__main__":
    main()

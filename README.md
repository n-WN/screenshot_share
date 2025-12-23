# 定时截图实时同步（localhost）

在 macOS 上定时截图，并通过 TCP 自定义协议实时同步到本地对端平台 `av_platform`（用于联调验证“确实到达对端”）。

## 功能

- 按设定间隔自动全屏截图
- 通过 TCP 发送到对端平台并等待 ACK
- 发送成功后可选择删除本地文件
- 支持 `--test-image`（不截屏，发送内置 PNG，便于在 localhost 做自动化测试）

## 运行（localhost）

1) 启动对端平台：

```bash
TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
python3 -m av_platform.server --host 127.0.0.1 --port 8765 --out ./av_platform/received --token "$TOKEN"
```

2) 发送截图：

```bash
python3 -m screenshot_share.screenshot_sender --host 127.0.0.1 --port 8765 --token "$TOKEN" --interval 2
```

只发送一次并退出：

```bash
python3 -m screenshot_share.screenshot_sender --token "$TOKEN" --once
```

发送 N 次后退出：

```bash
python3 -m screenshot_share.screenshot_sender --token "$TOKEN" --interval 2 --count 10
```

联调用（不截屏，发送内置 1x1 PNG）：

```bash
python3 -m screenshot_share.screenshot_sender --token "$TOKEN" --test-image --once
```

## 与音频同时持续（推荐）

从仓库根目录一键启动：

```bash
python3 realtime_session.py --test
```

## TLS（可选）

如果对端不在 localhost，请使用 TLS（`--tls`）或 SSH 隧道，避免明文被窃听。

`screenshot_sender` 在 `--host` 非 localhost 时默认拒绝明文连接；如确实需要明文联调，请显式加 `--unsafe-plain`。

## 可选配置

- 环境变量：`AV_PLATFORM_HOST` / `AV_PLATFORM_PORT` / `INTERVAL_SECONDS`
- 或复制 `config.example.py` 为 `config.py` 固定参数

## 权限

首次运行需要授予“屏幕录制/截屏”权限（系统可能会弹窗）。

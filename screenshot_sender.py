#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from __future__ import annotations

import argparse
import base64
import os
import subprocess
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

if __package__ in {None, ""}:
    raise SystemExit("Run from repo root: python3 -m screenshot_share.screenshot_sender ...")

from av_transport.net import is_loopback_host  # noqa: E402
from av_transport.sync_client import AvSyncClient, ConnectOptions, now_ms, new_id  # noqa: E402


def screencapture_to_file(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["/usr/sbin/screencapture", "-x", "-t", "png", str(path)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


_TEST_PNG_1X1 = base64.b64decode(
    b"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMB/azm1v8AAAAASUVORK5CYII="
)


def load_config_defaults() -> Dict[str, Any]:
    defaults: Dict[str, Any] = {}
    try:
        from . import config as cfg  # type: ignore

        defaults["host"] = getattr(cfg, "AV_PLATFORM_HOST", None)
        defaults["port"] = getattr(cfg, "AV_PLATFORM_PORT", None)
        defaults["token"] = getattr(cfg, "AV_TOKEN", None)
        defaults["session_id"] = getattr(cfg, "AV_SESSION_ID", None)
        defaults["interval_s"] = getattr(cfg, "INTERVAL_SECONDS", None)
        defaults["on_start"] = getattr(cfg, "SCREENSHOT_ON_START", None)
        defaults["delete_after_send"] = getattr(cfg, "DELETE_AFTER_SEND", None)
        defaults["save_dir"] = getattr(cfg, "SAVE_DIR", None)
    except Exception:
        pass
    return {k: v for k, v in defaults.items() if v is not None}


def parse_args() -> argparse.Namespace:
    cfg = load_config_defaults()

    def _env(name: str) -> Optional[str]:
        value = os.environ.get(name)
        return value.strip() if value else None

    parser = argparse.ArgumentParser(description="定时截图并实时同步到对端平台（TCP 自定义协议）")
    parser.add_argument("--host", default=cfg.get("host") or _env("AV_PLATFORM_HOST") or "127.0.0.1")
    parser.add_argument("--port", type=int, default=int(cfg.get("port") or _env("AV_PLATFORM_PORT") or 8765))
    parser.add_argument("--token", default=cfg.get("token") or _env("AV_TOKEN") or "", help="共享 token（建议配合 TLS）")
    parser.add_argument("--session-id", default=cfg.get("session_id") or _env("AV_SESSION_ID") or "", help="会话 id（为空则自动生成）")
    parser.add_argument("--tls", action=argparse.BooleanOptionalAction, default=False, help="启用 TLS")
    parser.add_argument("--tls-insecure", action=argparse.BooleanOptionalAction, default=False, help="跳过 TLS 证书校验（仅自签名联调）")
    parser.add_argument("--tls-ca", default=_env("AV_TLS_CA") or "", help="TLS CA 文件（PEM）")
    parser.add_argument("--tls-server-name", default=_env("AV_TLS_SERVER_NAME") or "", help="TLS SNI/校验域名")
    parser.add_argument("--unsafe-plain", action="store_true", help="允许非 localhost 明文传输（不安全，不推荐）")
    parser.add_argument("--interval", type=float, default=float(cfg.get("interval_s") or _env("INTERVAL_SECONDS") or 10.0))
    parser.add_argument("--once", action="store_true", help="只发送一次并退出")
    parser.add_argument("--count", type=int, default=0, help="发送 N 次后退出（0=无限）")
    parser.add_argument(
        "--on-start",
        action=argparse.BooleanOptionalAction,
        default=bool(cfg.get("on_start", True)),
        help="启动时是否先发送一次",
    )
    parser.add_argument(
        "--delete-after-send",
        action=argparse.BooleanOptionalAction,
        default=bool(cfg.get("delete_after_send", True)),
        help="发送成功后是否删除本地截图",
    )
    parser.add_argument("--save-dir", default=str(cfg.get("save_dir") or "screenshots"))
    parser.add_argument("--test-image", action="store_true", help="不截屏，发送内置 1x1 PNG（用于本地联调）")
    return parser.parse_args()


def send_screenshot(client: AvSyncClient, *, image_bytes: bytes, name: str) -> str:
    msg_id = new_id()
    ack = client.request_ack(
        {
            "v": 1,
            "type": "screenshot",
            "id": msg_id,
            "ts": now_ms(),
            "client": "screenshot_share",
            "format": "png",
            "name": name,
        },
        image_bytes,
    )
    if not ack.get("ok"):
        raise RuntimeError(f"server error: {ack.get('error')}")
    return str(ack.get("path") or "")


def prepare_screenshot_bytes(args: argparse.Namespace) -> tuple[bytes, str, Optional[Path]]:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    if args.test_image:
        image_bytes = _TEST_PNG_1X1
        name = f"test_{ts}.png"
        local_path: Optional[Path] = None
    else:
        name = f"screenshot_{ts}.png"
        local_path = Path(args.save_dir) / name
        screencapture_to_file(local_path)
        image_bytes = local_path.read_bytes()
    return image_bytes, name, local_path


def send_one(args: argparse.Namespace, client: AvSyncClient) -> None:
    image_bytes, name, local_path = prepare_screenshot_bytes(args)
    saved_path = send_screenshot(client, image_bytes=image_bytes, name=name)
    print(f"[screenshot_share] sent {name} -> {saved_path}")

    if local_path and args.delete_after_send:
        try:
            local_path.unlink()
        except FileNotFoundError:
            pass


def main() -> int:
    args = parse_args()

    if args.count < 0:
        print("--count must be >= 0", file=sys.stderr)
        return 2
    if not args.once and args.count != 1 and args.interval <= 0:
        print("--interval must be > 0", file=sys.stderr)
        return 2
    if not args.token:
        print("--token (or env AV_TOKEN) is required", file=sys.stderr)
        return 2
    if not args.tls and not args.unsafe_plain and not is_loopback_host(args.host):
        print("refuse plain TCP to non-localhost; use --tls (recommended) or --unsafe-plain", file=sys.stderr)
        return 2
    if not args.session_id:
        args.session_id = uuid.uuid4().hex

    try:
        remaining = 1 if args.once else (args.count if args.count > 0 else None)
        client = AvSyncClient(
            ConnectOptions(
                host=args.host,
                port=args.port,
                token=args.token,
                client_name="screenshot_share",
                session_id=args.session_id,
                tls=bool(args.tls),
                tls_server_name=(args.tls_server_name or None),
                tls_ca_file=(args.tls_ca or None),
                tls_insecure=bool(args.tls_insecure),
            )
        )
        try:
            if args.on_start and (remaining is None or remaining > 0):
                send_one(args, client)
                if remaining is not None:
                    remaining -= 1

            while remaining is None or remaining > 0:
                time.sleep(args.interval)
                send_one(args, client)
                if remaining is not None:
                    remaining -= 1
        finally:
            client.close()
    except KeyboardInterrupt:
        print("\n[screenshot_share] stopped")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())

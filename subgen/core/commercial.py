from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import platform
import socket
import uuid
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

from subgen.core.utils import app_data_dir, app_root


LICENSE_FILE = "license.json"
TRIAL_FILE = "trial.json"
ACTIVATION_CODE_PREFIX = "SGA1-"
DEFAULT_LICENSE_SECRET = "replace-this-secret-before-public-release"
LICENSE_SECRET_ENV = "SUBGEN_LICENSE_SECRET"
RELEASE_MODE_ENV = "SUBGEN_RELEASE_MODE"
RELEASE_MODE_INTERNAL = "internal_beta"
RELEASE_MODE_TRIAL = "trial_7d"
LEGACY_RELEASE_MODE_TRIAL = "trial_30d"
RELEASE_MODE_STANDARD = "standard"
TRIAL_DAYS = 7


class LicenseError(ValueError):
    pass


@dataclass
class LicenseState:
    edition: str
    customer: str
    expires_at: str
    machine_code: str
    issued_at: str
    note: str
    signature: str
    valid: bool
    error: str = ""

    @property
    def is_activated(self) -> bool:
        return self.valid and self.edition == "pro"

    @property
    def is_expired(self) -> bool:
        if not self.expires_at:
            return False
        try:
            return date.fromisoformat(self.expires_at) < date.today()
        except ValueError:
            return True

    @property
    def edition_label(self) -> str:
        if self.is_activated:
            return "专业版"
        if self.error:
            return "未授权"
        return "免费版"

    @property
    def activation_status(self) -> str:
        if self.is_activated:
            return f"当前版本：专业版，有效期至 {self.expires_at}"
        if self.error:
            return f"许可证无效：{self.error}"
        return "当前版本：免费版，可输入授权码升级为专业版"


@dataclass
class TrialState:
    started_at: str
    expires_at: str
    days_left: int
    active: bool


@dataclass
class AccessProfile:
    release_mode: str
    edition_label: str
    status_text: str
    can_burn_video: bool
    paywall_message: str
    trial_state: TrialState | None = None


def _secret() -> str:
    value = os.environ.get(LICENSE_SECRET_ENV, "").strip()
    if value:
        return value
    return DEFAULT_LICENSE_SECRET


def is_default_license_secret() -> bool:
    return _secret() == DEFAULT_LICENSE_SECRET


def _ensure_release_secret_configured() -> None:
    # 内测模式允许用占位密钥，便于快速验证；公开发布模式必须设置真实密钥。
    if release_mode() == RELEASE_MODE_INTERNAL:
        return
    if is_default_license_secret():
        raise LicenseError(
            f"未配置授权密钥。请设置环境变量 {LICENSE_SECRET_ENV} 后再生成或验证授权码。"
        )


def _license_core(data: dict) -> dict:
    return {
        "customer": str(data.get("customer", "")).strip(),
        "edition": str(data.get("edition", "pro")).strip() or "pro",
        "expires_at": str(data.get("expires_at", "")).strip(),
        "machine_code": str(data.get("machine_code", "")).strip().upper(),
        "issued_at": str(data.get("issued_at", "")).strip(),
        "note": str(data.get("note", "")).strip(),
    }


def _canonical_json(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _urlsafe_b64encode(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii").rstrip("=")


def _urlsafe_b64decode(text: str) -> str:
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode((text + padding).encode("ascii")).decode("utf-8")


def current_machine_code() -> str:
    raw = "|".join(
        [
            platform.system(),
            platform.release(),
            platform.machine(),
            socket.gethostname(),
            hex(uuid.getnode()),
        ]
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16].upper()


def sign_license_payload(payload: dict) -> str:
    _ensure_release_secret_configured()
    body = _canonical_json(payload).encode("utf-8")
    return hmac.new(_secret().encode("utf-8"), body, hashlib.sha256).hexdigest().upper()


def license_file_path() -> Path:
    return app_data_dir() / LICENSE_FILE


def trial_file_path() -> Path:
    return app_data_dir() / TRIAL_FILE


def release_mode() -> str:
    raw = os.environ.get(RELEASE_MODE_ENV, RELEASE_MODE_STANDARD).strip().lower()
    if raw == LEGACY_RELEASE_MODE_TRIAL:
        return RELEASE_MODE_TRIAL
    if raw in {RELEASE_MODE_INTERNAL, RELEASE_MODE_TRIAL, RELEASE_MODE_STANDARD}:
        return raw
    return RELEASE_MODE_STANDARD


def _load_or_create_trial_start_date() -> date:
    path = trial_file_path()
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return date.fromisoformat(str(data.get("started_at", "")))
        except Exception:
            pass

    started = date.today()
    payload = {"started_at": started.isoformat()}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return started


def load_trial_state() -> TrialState:
    started = _load_or_create_trial_start_date()
    expires = started + timedelta(days=TRIAL_DAYS - 1)
    days_left = max((expires - date.today()).days + 1, 0)
    return TrialState(
        started_at=started.isoformat(),
        expires_at=expires.isoformat(),
        days_left=days_left,
        active=days_left > 0,
    )


def resolve_access_profile(license_state: LicenseState | None = None) -> AccessProfile:
    state = license_state or load_license_state()
    mode = release_mode()

    if mode == RELEASE_MODE_INTERNAL:
        return AccessProfile(
            release_mode=mode,
            edition_label="内测版",
            status_text="当前版本：内测版（全功能开放）",
            can_burn_video=True,
            paywall_message="",
            trial_state=None,
        )

    if state.is_activated:
        return AccessProfile(
            release_mode=mode,
            edition_label="高级功能版",
            status_text=state.activation_status,
            can_burn_video=True,
            paywall_message="",
            trial_state=None,
        )

    if mode == RELEASE_MODE_TRIAL:
        trial = load_trial_state()
        if trial.active:
            return AccessProfile(
                release_mode=mode,
                edition_label=f"7天试用版（剩余{trial.days_left}天）",
                status_text=f"当前版本：7天试用版，有效期至 {trial.expires_at}",
                can_burn_video=True,
                paywall_message="",
                trial_state=trial,
            )
        return AccessProfile(
            release_mode=mode,
            edition_label="基础版",
            status_text="试用已到期：当前为基础版，可输入授权码升级为高级功能版",
            can_burn_video=False,
            paywall_message="烧录属于高级功能。试用已到期，请输入授权码升级。",
            trial_state=trial,
        )

    return AccessProfile(
        release_mode=mode,
        edition_label="基础版",
        status_text="当前版本：基础版（支持识别/编辑/导出），烧录需升级高级功能版",
        can_burn_video=False,
        paywall_message="烧录属于高级功能，请输入授权码升级到高级功能版。",
        trial_state=None,
    )


def distribution_docs() -> dict[str, Path]:
    root = app_root()
    return {
        "商业发布评估": root / "COMMERCIAL_READINESS.md",
        "第三方组件说明": root / "THIRD_PARTY_NOTICES.md",
        "许可协议模板": root / "EULA_TEMPLATE.md",
        "隐私政策模板": root / "PRIVACY_POLICY_TEMPLATE.md",
        "上线检查表": root / "RELEASE_CHECKLIST.md",
        "授权说明": root / "ACTIVATION_GUIDE.md",
        "密钥配置指南": root / "LICENSE_SECRET_SETUP.md",
        "GUI回归清单": root / "GUI_REGRESSION_CHECKLIST.md",
    }


def validate_license_data(data: dict) -> LicenseState:
    payload = _license_core(data)
    signature = str(data.get("signature", "")).strip().upper()
    expected = sign_license_payload(payload)
    if not signature:
        raise LicenseError("缺少签名")
    if not hmac.compare_digest(signature, expected):
        raise LicenseError("签名校验失败")

    if not payload["customer"]:
        raise LicenseError("缺少客户名称")
    if not payload["expires_at"]:
        raise LicenseError("缺少到期时间")
    try:
        expires_at = date.fromisoformat(payload["expires_at"])
    except ValueError as exc:
        raise LicenseError("到期时间格式错误，应为 YYYY-MM-DD") from exc
    if expires_at < date.today():
        raise LicenseError("许可证已过期")

    expected_machine = current_machine_code()
    target_machine = payload["machine_code"] or expected_machine
    if target_machine != expected_machine:
        raise LicenseError("许可证机器码与当前设备不匹配")

    return LicenseState(
        edition=payload["edition"],
        customer=payload["customer"],
        expires_at=payload["expires_at"],
        machine_code=target_machine,
        issued_at=payload["issued_at"],
        note=payload["note"],
        signature=signature,
        valid=True,
    )


def load_license_state() -> LicenseState:
    path = license_file_path()
    if not path.exists():
        return LicenseState(
            edition="free",
            customer="",
            expires_at="",
            machine_code=current_machine_code(),
            issued_at="",
            note="",
            signature="",
            valid=False,
        )
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return validate_license_data(data)
    except Exception as exc:
        return LicenseState(
            edition="free",
            customer="",
            expires_at="",
            machine_code=current_machine_code(),
            issued_at="",
            note="",
            signature="",
            valid=False,
            error=str(exc),
        )


def save_license_data(data: dict) -> Path:
    state = validate_license_data(data)
    payload = {
        "customer": state.customer,
        "edition": state.edition,
        "expires_at": state.expires_at,
        "machine_code": state.machine_code,
        "issued_at": state.issued_at,
        "note": state.note,
    }
    # Persist a machine-bound signature so later reloads validate the saved file.
    payload["signature"] = sign_license_payload(payload)
    path = license_file_path()
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def import_license_file(source: str | Path) -> LicenseState:
    path = Path(source)
    data = json.loads(path.read_text(encoding="utf-8"))
    save_license_data(data)
    return load_license_state()


def clear_license() -> None:
    license_file_path().unlink(missing_ok=True)


def build_license_payload(
    customer: str,
    expires_at: str,
    machine_code: str,
    edition: str = "pro",
    note: str = "",
) -> dict:
    payload = {
        "customer": customer.strip(),
        "edition": edition.strip() or "pro",
        "expires_at": expires_at.strip(),
        "machine_code": machine_code.strip().upper(),
        "issued_at": datetime.now().strftime("%Y-%m-%d"),
        "note": note.strip(),
    }
    payload["signature"] = sign_license_payload(payload)
    return payload


def build_activation_code(payload: dict) -> str:
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return ACTIVATION_CODE_PREFIX + _urlsafe_b64encode(body)


def decode_activation_code(code: str) -> dict:
    normalized = "".join(code.strip().split())
    if not normalized:
        raise LicenseError("授权码为空")
    if not normalized.startswith(ACTIVATION_CODE_PREFIX):
        raise LicenseError("授权码前缀无效")
    body = normalized[len(ACTIVATION_CODE_PREFIX) :]
    try:
        decoded = _urlsafe_b64decode(body)
        data = json.loads(decoded)
    except Exception as exc:
        raise LicenseError("授权码格式无效") from exc
    if not isinstance(data, dict):
        raise LicenseError("授权码内容无效")
    return data


def activate_from_code(code: str) -> LicenseState:
    data = decode_activation_code(code)
    save_license_data(data)
    return load_license_state()

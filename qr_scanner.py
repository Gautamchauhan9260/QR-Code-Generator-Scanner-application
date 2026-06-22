"""Import-compatible entry point for the QR scanner implementation."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

_path = Path(__file__).with_name("QR scanner.py")
_spec = spec_from_file_location("qr_scanner_impl", _path)
if _spec is None or _spec.loader is None:
    raise ImportError(f"Unable to load QR scanner from {_path}")
_module = module_from_spec(_spec)
_spec.loader.exec_module(_module)

QRCodeScanner = _module.QRCodeScanner

__all__ = ["QRCodeScanner"]

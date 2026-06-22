"""Import-compatible entry point for the QR generator implementation."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

_path = Path(__file__).with_name("QR generator.py")
_spec = spec_from_file_location("qr_generator_impl", _path)
if _spec is None or _spec.loader is None:
    raise ImportError(f"Unable to load QR generator from {_path}")
_module = module_from_spec(_spec)
_spec.loader.exec_module(_module)

QRCodeGenerator = _module.QRCodeGenerator

__all__ = ["QRCodeGenerator"]

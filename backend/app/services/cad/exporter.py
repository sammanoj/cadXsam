import subprocess
import sys
from pathlib import Path


class CadExporter:
    def convert(self, stl_path: Path, out_path: Path, target_format: str = None) -> bool:
        ext = out_path.suffix.lower()
        source_ext = stl_path.suffix.lower()

        if ext == source_ext:
            return True

        code = self._build_conversion_code(stl_path, out_path)
        if not code:
            return False

        try:
            proc = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True,
                text=True,
                timeout=30,
            )
            return proc.returncode == 0
        except Exception:
            return False

    def _build_conversion_code(self, src: Path, dst: Path) -> str | None:
        ext = dst.suffix.lower()
        if ext == ".step":
            return (
                f"import cadquery as cq; "
                f"result = cq.importers.importStep({str(src)!r}); "
                f"cq.exporters.export(result, {str(dst)!r})"
            )
        elif ext == ".glb":
            return (
                f"import trimesh; "
                f"m = trimesh.load({str(src)!r}); "
                f"m.export({str(dst)!r}, file_type='glb')"
            )
        return None

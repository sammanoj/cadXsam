from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse

from app.services.cad.exporter import CadExporter

router = APIRouter()

SUPPORTED_FORMATS = {"stl", "step", "glb"}


@router.get("/export/{project_id}/{format}")
async def export_model(project_id: str, format: str, request: Request):
    if format not in SUPPORTED_FORMATS:
        raise HTTPException(status_code=400, detail=f"Unsupported format. Use: {SUPPORTED_FORMATS}")

    storage = request.app.state.storage
    project_dir = storage.get_project_dir(project_id)
    stl_path = project_dir / "output.stl"

    if not stl_path.exists():
        raise HTTPException(status_code=404, detail="No model found. Generate one first.")

    exporter = CadExporter()
    if format == "stl":
        return FileResponse(str(stl_path), media_type="application/sla", filename="model.stl")

    out_path = project_dir / f"output.{format}"
    if not out_path.exists():
        success = exporter.convert(stl_path, out_path)
        if not success:
            raise HTTPException(status_code=500, detail="Export conversion failed")

    media_types = {"step": "model/step", "glb": "model/gltf-binary"}
    return FileResponse(str(out_path), media_type=media_types.get(format, "application/octet-stream"),
                        filename=f"model.{format}")

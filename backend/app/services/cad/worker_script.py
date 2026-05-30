import json
import os
import sys
import traceback


def main():
    sys.stdin.reconfigure(encoding="utf-8", line_buffering=True)
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

    import cadquery as cq

    sys.stdout.write("READY\n")
    sys.stdout.flush()

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            task = json.loads(line)
            task_id = task.get("id", "?")
            code = task.get("code", "")
            out_dir = task.get("out_dir", "")

            exec_globals = {"cq": cq, "__builtins__": __builtins__}
            exec(code, exec_globals)

            result = exec_globals.get("result")
            if result is None:
                resp = {"id": task_id, "status": "error", "msg": "No 'result' variable in code"}
            else:
                stl_path = os.path.join(out_dir, "output.stl")
                cq.exporters.export(result, stl_path)
                resp = {"id": task_id, "status": "ok", "stl": "output.stl"}
        except Exception:
            resp = {"id": task.get("id", "?"), "status": "error", "msg": traceback.format_exc()}

        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()

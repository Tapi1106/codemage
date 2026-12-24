"""Přepočítá očekávané výstupy uložených programů pomocí GCC, i s kontrolou UB."""
import json
from pathlib import Path
import subprocess
import tempfile


def verify() -> None:
    path = Path(__file__).with_name("programs.json")
    cases = json.loads(path.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as work:
        source = Path(work) / "main.c"
        binary = Path(work) / "main.exe"
        for case in cases:
            source.write_text(case["code"] + "\n", encoding="utf-8")
            results = []
            for flags in ([], ["-fsanitize=undefined", "-fsanitize-undefined-trap-on-error"]):
                subprocess.run(["gcc", "-std=c17", "-Wall", "-Wextra", *flags, str(source),
                                "-lm", "-o", str(binary)], check=True, stderr=subprocess.DEVNULL)
                result = subprocess.run([str(binary)], input=case.get("input", ""),
                                        capture_output=True, text=True, encoding="utf-8", timeout=3, check=True)
                results.append(result.stdout)
            if results[0] != results[1]:
                raise ValueError(case["name"])
            case["output"] = results[0]
    path.write_text(json.dumps(cases, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")
    print(f"GCC: {len(cases)} programů, obě sestavení souhlasí.")


def verify_errors() -> None:
    """Co má hra odmítnout při překladu, musí odmítnout i GCC. Chyby běhu GCC přeloží."""
    cases = json.loads(Path(__file__).with_name("errors.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as work:
        source = Path(work) / "main.c"
        binary = Path(work) / "main.exe"
        for case in cases:
            source.write_text(case["code"] + "\n", encoding="utf-8")
            result = subprocess.run(["gcc", "-std=c17", "-Wall", "-Wextra", str(source), "-lm", "-o", str(binary)],
                                    capture_output=True)
            if (result.returncode != 0) != (case["kind"] == "compile"):
                raise ValueError(case["name"])
    print(f"GCC: {len(cases)} chybných programů, verdikt překladu souhlasí.")


if __name__ == "__main__":
    verify()
    verify_errors()

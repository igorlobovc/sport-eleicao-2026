"""Protege dados/: pytest chama geradores com efeito colateral. Não altera testes.
Cada escrita pretendida precisa ser idêntica ao arquivo versionado existente.
"""
import pathlib, os
_original = pathlib.Path.write_text
ROOT = pathlib.Path(__file__).resolve().parents[4]
def guarded(self, data, *a, **kw):
    path = self.resolve()
    if path.is_relative_to(ROOT) and not path.is_relative_to(ROOT / "revisoes/scripts/codex") and path != ROOT / "revisoes/2026-11-29_codex_auditoria.md":
        enc = kw.get("encoding", a[0] if a else "utf-8") or "utf-8"
        if not path.exists() or path.read_text(encoding=enc) != data:
            raise AssertionError("Gerador diverge do arquivo existente: " + str(path.relative_to(ROOT)))
        return len(data)
    return _original(self, data, *a, **kw)
pathlib.Path.write_text = guarded

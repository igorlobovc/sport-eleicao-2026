"""Os testes chamam os geradores de src/ sem gravar em dados/: carregar.gravar só confere (auditoria do Codex de 29/11/2026)."""
import os

os.environ["SPORT_SO_CONFERIR"] = "1"

"""Backup diário automático do banco, na pasta `backup/` ao lado dele (padrão do usuário).

Uma cópia por dia, feita na primeira abertura do programa naquele dia; guarda as 30 mais recentes.
A cópia usa a API de backup do SQLite: arquivo consistente mesmo com outra pessoa usando.
As fotos da chapa vão para backup/fotos_chapas/ (só as novas: uma foto guardada nunca muda) e lá
ficam mesmo se forem removidas pelo programa.
"""

import datetime
import shutil
import sqlite3
from pathlib import Path

COPIAS_MANTIDAS = 30


def espelhar_fotos(pasta_dados: Path) -> int:
    """Copia para backup/fotos_chapas as fotos que ainda não estão lá. Devolve quantas."""
    origem = pasta_dados / "fotos_chapas"
    if not origem.is_dir():
        return 0
    destino = pasta_dados / "backup" / "fotos_chapas"
    copiadas = 0
    for foto in origem.rglob("*"):
        alvo = destino / foto.relative_to(origem)
        if foto.is_file() and "_removidas" not in foto.parts and not alvo.exists():
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(foto, alvo)
            copiadas += 1
    return copiadas


def fazer_backup_diario(banco: Path, hoje: datetime.date,
                        manter: int = COPIAS_MANTIDAS) -> Path | None:
    """Faz a cópia do dia (se ainda não existir) e apaga as mais antigas. Devolve a cópia nova."""
    pasta = banco.parent / "backup"
    pasta.mkdir(exist_ok=True)
    destino = pasta / f"{banco.stem}_{hoje.isoformat()}{banco.suffix}"
    nova = None
    if not destino.exists():
        provisorio = destino.with_suffix(".tmp")
        origem = sqlite3.connect(banco, timeout=10)
        copia = sqlite3.connect(provisorio)
        try:
            origem.backup(copia)
        finally:
            copia.close()
            origem.close()
        provisorio.replace(destino)  # só ganha o nome final se a cópia terminou
        nova = destino
    for antiga in sorted(pasta.glob(f"{banco.stem}_????-??-??{banco.suffix}"))[:-manter]:
        antiga.unlink()
    if nova is not None:  # uma vez por dia: as fotos novas também
        try:
            espelhar_fotos(banco.parent)
        except OSError:
            pass  # sem conseguir copiar as fotos, o programa abre do mesmo jeito
    return nova

"""Fotos da chapa (na mesa, com a régua mostrando a flecha), guardadas ao lado do banco.

Pasta: dados/fotos_chapas/<id do registro>/  — uma pasta por peça, os arquivos copiados com um
número na frente (001_foto.jpg). Remover uma foto a manda para fotos_chapas/_removidas/ (nada
some de vez por engano); excluir o registro de vez pela Lixeira leva a pasta da peça para lá.
"""

import datetime
import shutil
from pathlib import Path

EXTENSOES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
FILTRO = "Imagens (*.jpg *.jpeg *.png *.bmp *.webp)"


class FotosDaChapa:
    def __init__(self, pasta_dados: Path) -> None:
        self.raiz = pasta_dados / "fotos_chapas"

    def _pasta(self, registro_id: int) -> Path:
        return self.raiz / str(registro_id)

    def listar(self, registro_id: int | None) -> list[Path]:
        if registro_id is None or not self._pasta(registro_id).is_dir():
            return []
        return sorted(f for f in self._pasta(registro_id).iterdir()
                      if f.suffix.lower() in EXTENSOES)

    def adicionar(self, registro_id: int, origem: Path) -> Path:
        """Copia a foto para a pasta da peça e devolve o caminho novo."""
        if origem.suffix.lower() not in EXTENSOES:
            raise ValueError(f"Não é uma imagem: {origem.name}")
        pasta = self._pasta(registro_id)
        pasta.mkdir(parents=True, exist_ok=True)
        numeros = [int(f.name[:3]) for f in pasta.iterdir() if f.name[:3].isdigit()]
        destino = pasta / f"{max(numeros, default=0) + 1:03d}_{origem.name}"
        shutil.copy2(origem, destino)
        return destino

    def _para_removidas(self, caminho: Path, nome: str) -> None:
        removidas = self.raiz / "_removidas"
        removidas.mkdir(parents=True, exist_ok=True)
        carimbo = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.move(str(caminho), str(removidas / f"{carimbo}_{nome}"))

    def remover(self, foto: Path) -> None:
        self._para_removidas(foto, f"{foto.parent.name}_{foto.name}")

    def excluir_registro(self, registro_id: int) -> None:
        if self._pasta(registro_id).is_dir():
            self._para_removidas(self._pasta(registro_id), f"registro_{registro_id}")

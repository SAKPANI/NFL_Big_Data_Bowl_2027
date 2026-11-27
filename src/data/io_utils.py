"""Utilitaires d'entrée/sortie économes en mémoire (contrainte 8 Go de RAM) et compatibles Kaggle."""

from __future__ import annotations

import gc
import os
from pathlib import Path
from typing import Iterable, Optional

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

try:
    import psutil
except ImportError:
    psutil = None

SEED = 42


def get_data_dir() -> Path:
    """Retourne le dossier des données brutes (Kaggle ou local)."""
    kaggle_path = Path("/kaggle/input/nfl-big-data-bowl-2027")
    if kaggle_path.exists():
        return kaggle_path
    local_path = Path("nfl-big-data-bowl-2027")
    if local_path.exists():
        return local_path
    return Path("..") / "nfl-big-data-bowl-2027"


def get_processed_dir() -> Path:
    """Retourne le dossier des données traitées (Parquet), en le créant si besoin."""
    if Path("/kaggle/working").exists():
        out = Path("/kaggle/working/processed")
    else:
        out = Path("data") / "processed"
        if not Path("nfl-big-data-bowl-2027").exists() and (Path("..") / "nfl-big-data-bowl-2027").exists():
            out = Path("..") / "data" / "processed"
    out.mkdir(parents=True, exist_ok=True)
    return out


def memoire_go() -> Optional[float]:
    """Mémoire RSS utilisée par ce processus, en Go."""
    if psutil is None:
        return None
    return psutil.Process(os.getpid()).memory_info().rss / 1e9


def taille_fichier_mo(chemin: Path) -> float:
    """Taille d'un fichier sur disque en Mo."""
    return Path(chemin).stat().st_size / 1e6


def reduire_memoire(df: pd.DataFrame) -> pd.DataFrame:
    """Réduit l'empreinte mémoire des colonnes numériques sans perte d'information utile."""
    for c in df.select_dtypes(include=["float64"]).columns:
        df[c] = df[c].astype("float32")
    for c in df.select_dtypes(include=["int64"]).columns:
        c_min, c_max = df[c].min(), df[c].max()
        if c_min >= -2147483648 and c_max <= 2147483647:
            df[c] = df[c].astype("int32")
    return df


def csv_vers_parquet_par_morceaux(
    chemin_csv: Path,
    chemin_parquet: Path,
    chunksize: int = 500_000,
    usecols: Optional[Iterable[str]] = None,
    dtypes: Optional[dict] = None,
) -> int:
    """Convertit un gros CSV en Parquet par morceaux sans tout charger en RAM."""
    chemin_csv = Path(chemin_csv)
    chemin_parquet = Path(chemin_parquet)
    chemin_parquet.parent.mkdir(parents=True, exist_ok=True)

    writer = None
    total_lignes = 0
    schema = None

    reader = pd.read_csv(
        chemin_csv,
        chunksize=chunksize,
        usecols=usecols,
        dtype=dtypes,
        low_memory=False,
    )
    for chunk in reader:
        chunk = reduire_memoire(chunk)
        total_lignes += len(chunk)
        table = pa.Table.from_pandas(chunk, preserve_index=False)
        if writer is None:
            schema = table.schema
            writer = pq.ParquetWriter(chemin_parquet, schema, compression="snappy")
        else:
            table = table.cast(schema)
        writer.write_table(table)
        del chunk, table
        gc.collect()

    if writer is not None:
        writer.close()
    return total_lignes


def joindre_avec_controle(
    gauche: pd.DataFrame,
    droite: pd.DataFrame,
    cle: str | list[str],
    how: str = "left",
    validate: str = "m:1",
) -> pd.DataFrame:
    """Jointure avec rapport d'effectifs et vérification de cardinalité."""
    n_avant = len(gauche)
    res = gauche.merge(droite, on=cle, how=how, validate=validate, indicator=True)
    n_non_apparie = int((res["_merge"] == "left_only").sum())
    pct = 100.0 * n_non_apparie / max(n_avant, 1)
    print(f"Lignes avant : {n_avant} | après : {len(res)} | left_only : {n_non_apparie} ({pct:.1f} %)")
    if how == "left":
        assert len(res) == n_avant, "Lignes dupliquées ou perdues : vérifier la clé"
    return res.drop(columns="_merge")


def journal_effectif(etape: str, df: pd.DataFrame, col_joueur: str = "nfl_id") -> None:
    """Affiche le nombre de lignes et de joueurs uniques à une étape donnée."""
    print(f"[{etape}] lignes={len(df):,}, joueurs_uniques={df[col_joueur].nunique():,}")

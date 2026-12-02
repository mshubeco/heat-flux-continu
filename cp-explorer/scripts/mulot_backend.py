# -*- coding: utf-8 -*-
"""Wrap MuLOT (AnnabelleGillet/MuLOT) pour le CP explorer HEAT.

Exécute CP-ALS et CoupledALS via le JAR local MuLOT + scala-cli, au plus proche
de l’API Scala officielle (ALS / CoupledALS, lambdas Kruskal, toExplicitValues).

Réutilise le téléchargement JAR de ``heat_coupled_als_utils``.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd

_PARENT = Path(__file__).resolve().parent.parent
if str(_PARENT) not in sys.path:
    sys.path.insert(0, str(_PARENT))

from heat_coupled_als_utils import (  # noqa: E402
    MULOT_JAR_NAME,
    _find_java,
    _find_scala_cli,
    _tensor_csv_field,
    download_mulot_jar,
)


def signal_pct_from_lambdas(lambdas) -> list[float]:
    """% du signal = |λ_r| / Σ|λ| × 100 (Kruskal MuLOT)."""
    lam = np.asarray(lambdas, dtype=float)
    abs_l = np.abs(lam)
    tot = float(abs_l.sum())
    if tot < 1e-18:
        n = len(abs_l)
        return [round(100.0 / n, 2) for _ in range(n)] if n else []
    return [round(float(100.0 * x / tot), 2) for x in abs_l]


def _write_tensor_csv(
    path: Path,
    ids_a: list,
    ids_b: list,
    ids_c: list,
    ii: np.ndarray,
    jj: np.ndarray,
    kk: np.ndarray,
    vv: np.ndarray,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, j, k, v in zip(ii.tolist(), jj.tolist(), kk.tolist(), vv.tolist()):
        rows.append(
            {
                "d0": _tensor_csv_field(ids_a[i]),
                "d1": _tensor_csv_field(ids_b[j]),
                "d2": _tensor_csv_field(ids_c[k]),
                "val": float(v),
            }
        )
    pd.DataFrame(rows).to_csv(path, index=False)


def _explicit_to_matrix(df: pd.DataFrame, ids: list[str], rank: int) -> np.ndarray:
    """Map entity,rank,value → matrice (len(ids)×rank), ordre des ids fourni."""
    idx = {str(e): i for i, e in enumerate(ids)}
    M = np.zeros((len(ids), rank), dtype=np.float64)
    for ent, r, v in zip(df["entity"].astype(str), df["rank"].astype(int), df["value"].astype(float)):
        i = idx.get(ent)
        if i is None or r < 0 or r >= rank:
            continue
        M[i, r] = float(v)
    return M


def _write_cp_runner(
    work: Path,
    *,
    tensor_csv: str,
    dim_names: tuple[str, str, str],
    rank: int,
    max_iter: int,
    print_every: int,
    prefix: str,
) -> Path:
    scala = work / "HeatCpAlsRunner.scala"
    d0, d1, d2 = dim_names
    code = textwrap.dedent(
        f"""
        import mulot.local.Tensor
        import mulot.local.tensordecomposition.cp.ALS
        import java.nio.file.Paths
        import scala.io.Source
        import scala.util.Using

        object HeatCpAlsRunner {{
          val outDir = Paths.get("{work.as_posix()}")

          def readTensorCsv(path: java.nio.file.Path, dimNames: Array[String]): Tensor = {{
            var data: Map[Array[_], Double] = Map.empty
            Using.resource(Source.fromFile(path.toFile, "UTF-8")) {{ src =>
              src.getLines().drop(1).foreach {{ line =>
                val parts = line.split(",", -1)
                if (parts.length >= 4) {{
                  val w = parts(parts.length - 1).toDouble
                  val d2 = parts(parts.length - 2)
                  val d0 = parts(0)
                  val d1 = if (parts.length > 4) parts.slice(1, parts.length - 2).mkString(",") else parts(1)
                  data += Array[Any](d0, d1, d2) -> w
                }}
              }}
            }}
            Tensor(data, 3, dimNames)
          }}

          def writeExplicit(prefix: String, explicit: Map[String, Array[Map[Any, Double]]]): Unit = {{
            for ((dimName, rankMaps) <- explicit) {{
              val sb = new StringBuilder("entity,rank,value\\n")
              for (r <- rankMaps.indices; (entity, value) <- rankMaps(r)) {{
                sb.append(entity.toString.replace(",", " ")).append(",").append(r).append(",").append(value).append("\\n")
              }}
              java.nio.file.Files.writeString(outDir.resolve(prefix + "_" + dimName + "_explicit.csv"), sb.result())
            }}
          }}

          def writeLambdas(path: java.nio.file.Path, lambdas: Array[Double]): Unit = {{
            val sb = new StringBuilder("rank,lambda\\n")
            for (r <- lambdas.indices) {{
              sb.append(r).append(",").append(lambdas(r)).append("\\n")
            }}
            java.nio.file.Files.writeString(path, sb.result())
          }}

          def main(args: Array[String]): Unit = {{
            val tensor = readTensorCsv(outDir.resolve("{tensor_csv}"), Array("{d0}", "{d1}", "{d2}"))
            println("tensor: " + tensor.dimensionsSize.mkString("x") + " nnz=" + tensor.data.size)
            val cp = ALS(tensor, {rank})
              .withMaxIterations({max_iter})
              .withPrintEvery({print_every})
            val kruskal = cp.execute()
            writeExplicit("{prefix}", kruskal.toExplicitValues())
            writeLambdas(outDir.resolve("{prefix}_lambdas.csv"), kruskal.lambdas)
            val meta = "{{\\"method\\":\\"MuLOT-ALS\\",\\"rank\\":{rank},\\"nnz\\":" + tensor.data.size + "}}"
            java.nio.file.Files.writeString(outDir.resolve("{prefix}_mulot_meta.json"), meta)
          }}
        }}
        """
    ).strip()
    scala.write_text(code, encoding="utf-8")
    return scala


def _write_coupled_runner(
    work: Path,
    *,
    tensor1_csv: str,
    tensor2_csv: str,
    dims1: tuple[str, str, str],
    dims2: tuple[str, str, str],
    rank: int,
    max_iter: int,
    print_every: int,
    prefix: str,
    share_time: bool = False,
) -> Path:
    scala = work / "HeatCoupledAlsRunner.scala"
    a0, a1, a2 = dims1
    b0, b1, b2 = dims2
    # Défaut MuLOT README : Map(0 -> 0) USER seul ; share_time=True → + TEMPS
    coupled_map = "Map(0 -> 0, 2 -> 2)" if share_time else "Map(0 -> 0)"
    couple_note = "USER+TEMPS" if share_time else "USER"
    code = textwrap.dedent(
        f"""
        import mulot.local.Tensor
        import mulot.local.tensordecomposition.cp.CoupledALS
        import mulot.core.tensordecomposition.CoupledDimension
        import java.nio.file.Paths
        import scala.io.Source
        import scala.util.Using

        object HeatCoupledAlsRunner {{
          val outDir = Paths.get("{work.as_posix()}")

          def readTensorCsv(path: java.nio.file.Path, dimNames: Array[String]): Tensor = {{
            var data: Map[Array[_], Double] = Map.empty
            Using.resource(Source.fromFile(path.toFile, "UTF-8")) {{ src =>
              src.getLines().drop(1).foreach {{ line =>
                val parts = line.split(",", -1)
                if (parts.length >= 4) {{
                  val w = parts(parts.length - 1).toDouble
                  val d2 = parts(parts.length - 2)
                  val d0 = parts(0)
                  val d1 = if (parts.length > 4) parts.slice(1, parts.length - 2).mkString(",") else parts(1)
                  data += Array[Any](d0, d1, d2) -> w
                }}
              }}
            }}
            Tensor(data, 3, dimNames)
          }}

          def writeExplicit(prefix: String, explicit: Map[String, Array[Map[Any, Double]]]): Unit = {{
            for ((dimName, rankMaps) <- explicit) {{
              val sb = new StringBuilder("entity,rank,value\\n")
              for (r <- rankMaps.indices; (entity, value) <- rankMaps(r)) {{
                sb.append(entity.toString.replace(",", " ")).append(",").append(r).append(",").append(value).append("\\n")
              }}
              java.nio.file.Files.writeString(outDir.resolve(prefix + "_" + dimName + "_explicit.csv"), sb.result())
            }}
          }}

          def writeLambdas(path: java.nio.file.Path, lambdas: Array[Double]): Unit = {{
            val sb = new StringBuilder("rank,lambda\\n")
            for (r <- lambdas.indices) {{
              sb.append(r).append(",").append(lambdas(r)).append("\\n")
            }}
            java.nio.file.Files.writeString(path, sb.result())
          }}

          def main(args: Array[String]): Unit = {{
            val t1 = readTensorCsv(outDir.resolve("{tensor1_csv}"), Array("{a0}", "{a1}", "{a2}"))
            val t2 = readTensorCsv(outDir.resolve("{tensor2_csv}"), Array("{b0}", "{b1}", "{b2}"))
            println("t1: " + t1.dimensionsSize.mkString("x") + " nnz=" + t1.data.size)
            println("t2: " + t2.dimensionsSize.mkString("x") + " nnz=" + t2.data.size)
            println("coupled dims: {couple_note} → {coupled_map}")
            val coupled = CoupledALS(
              Array(t1, t2),
              {rank},
              Array(CoupledDimension(t1, t2, {coupled_map}))
            ).withMaxIterations({max_iter}).withPrintEvery({print_every})
            val result = coupled.execute()
            val explicit = result.toExplicitValues()
            writeExplicit("{prefix}_t1", explicit(0))
            writeExplicit("{prefix}_t2", explicit(1))
            writeLambdas(outDir.resolve("{prefix}_lambdas.csv"), result.lambdas)
            val meta = "{{\\"method\\":\\"MuLOT-CoupledALS\\",\\"couple\\":\\"{couple_note}\\",\\"rank\\":{rank},\\"nnz1\\":" + t1.data.size +
              ",\\"nnz2\\":" + t2.data.size + "}}"
            java.nio.file.Files.writeString(outDir.resolve("{prefix}_mulot_meta.json"), meta)
          }}
        }}
        """
    ).strip()
    scala.write_text(code, encoding="utf-8")
    return scala


def _run_scala(work: Path, scala_path: Path, main_class: str, lib_dir: Path) -> None:
    jar = download_mulot_jar(lib_dir)
    java = _find_java()
    scala_cli = _find_scala_cli()
    if not java:
        raise RuntimeError("Java introuvable (JDK 21+ requis pour MuLOT).")
    if not scala_cli:
        raise RuntimeError("scala-cli introuvable.")
    env = os.environ.copy()
    env["JAVA_HOME"] = str(Path(java).resolve().parent.parent)
    env["PATH"] = str(Path(java).resolve().parent) + os.pathsep + env.get("PATH", "")
    cmd = [
        scala_cli,
        "run",
        "--scala",
        "2.13.12",
        str(scala_path),
        "--extra-jars",
        str(jar),
        "--main-class",
        main_class,
    ]
    proc = subprocess.run(
        cmd,
        cwd=str(work),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    log_path = work / f"{main_class.lower()}_mulot.log"
    log_path.write_text((proc.stdout or "") + "\n" + (proc.stderr or ""), encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(
            f"MuLOT {main_class} exit={proc.returncode} — voir {log_path}\n"
            f"{(proc.stderr or proc.stdout or '')[-2000:]}"
        )


def run_mulot_cp_als(
    ii,
    jj,
    kk,
    vv,
    a_ids,
    b_ids,
    c_ids,
    *,
    rank: int,
    n_iter: int,
    work_dir: Path,
    dim_names: tuple[str, str, str] = ("user", "mid", "tbin"),
    prefix: str = "cp",
    print_every: int = 25,
    lib_dir: Path | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """CP-ALS MuLOT → (A, B, C, lambdas)."""
    work = Path(work_dir)
    work.mkdir(parents=True, exist_ok=True)
    tensor_csv = f"{prefix}_tensor.csv"
    _write_tensor_csv(work / tensor_csv, a_ids, b_ids, c_ids, ii, jj, kk, vv)
    scala = _write_cp_runner(
        work,
        tensor_csv=tensor_csv,
        dim_names=dim_names,
        rank=rank,
        max_iter=max(1, int(n_iter)),
        print_every=print_every,
        prefix=prefix,
    )
    _run_scala(work, scala, "HeatCpAlsRunner", Path(lib_dir or (work / "lib")))

    d0, d1, d2 = dim_names
    A = _explicit_to_matrix(pd.read_csv(work / f"{prefix}_{d0}_explicit.csv"), list(a_ids), rank)
    B = _explicit_to_matrix(pd.read_csv(work / f"{prefix}_{d1}_explicit.csv"), list(b_ids), rank)
    C = _explicit_to_matrix(pd.read_csv(work / f"{prefix}_{d2}_explicit.csv"), list(c_ids), rank)
    lam_df = pd.read_csv(work / f"{prefix}_lambdas.csv")
    lambdas = np.zeros(rank, dtype=np.float64)
    for r, v in zip(lam_df["rank"].astype(int), lam_df["lambda"].astype(float)):
        if 0 <= r < rank:
            lambdas[r] = float(v)
    return A, B, C, lambdas


def run_mulot_coupled_als(
    t1,
    t2,
    *,
    rank: int,
    n_iter: int,
    work_dir: Path,
    dims1: tuple[str, str, str] = ("user", "mid1", "tbin1"),
    dims2: tuple[str, str, str] = ("user", "mid2", "tbin2"),
    prefix: str = "coupled",
    print_every: int = 25,
    lib_dir: Path | None = None,
    share_time: bool = False,
) -> dict:
    """CoupledALS MuLOT — défaut README : USER (dim 0) ; option share_time → + TEMPS (dim 2)."""
    (i1, j1, k1, v1, a1, b1, c1) = t1
    (i2, j2, k2, v2, a2, b2, c2) = t2
    common = sorted(set(a1) & set(a2))
    if len(common) < 10:
        raise RuntimeError(f"Intersection user trop petite ({len(common)})")
    cmap = {u: i for i, u in enumerate(common)}
    a1_arr, a2_arr = np.array(a1), np.array(a2)
    u1, u2 = a1_arr[i1], a2_arr[i2]
    keep1 = np.fromiter((u in cmap for u in u1), dtype=bool, count=len(u1))
    keep2 = np.fromiter((u in cmap for u in u2), dtype=bool, count=len(u2))
    i1c = np.array([cmap[u] for u in u1[keep1]], dtype=np.int32)
    j1c, k1c, v1c = j1[keep1], k1[keep1], v1[keep1]
    i2c = np.array([cmap[u] for u in u2[keep2]], dtype=np.int32)
    j2c, k2c, v2c = j2[keep2], k2[keep2], v2[keep2]

    # Même calendrier si temps couplé (indices alignés sur l’intersection des bins)
    if share_time:
        common_days = sorted(set(c1) & set(c2))
        if len(common_days) < 2:
            raise RuntimeError(f"Intersection temps trop petite ({len(common_days)})")
        dmap = {d: i for i, d in enumerate(common_days)}
        c1_arr, c2_arr = np.array(c1), np.array(c2)
        t1lab, t2lab = c1_arr[k1c], c2_arr[k2c]
        kt1 = np.fromiter((t in dmap for t in t1lab), dtype=bool, count=len(t1lab))
        kt2 = np.fromiter((t in dmap for t in t2lab), dtype=bool, count=len(t2lab))
        i1c, j1c, v1c = i1c[kt1], j1c[kt1], v1c[kt1]
        k1c = np.array([dmap[t] for t in t1lab[kt1]], dtype=np.int32)
        i2c, j2c, v2c = i2c[kt2], j2c[kt2], v2c[kt2]
        k2c = np.array([dmap[t] for t in t2lab[kt2]], dtype=np.int32)
        c1 = list(common_days)
        c2 = list(common_days)
        # même nom de dim temps → CSV explicites alignés
        dims1 = (dims1[0], dims1[1], "tbin")
        dims2 = (dims2[0], dims2[1], "tbin")

    work = Path(work_dir)
    work.mkdir(parents=True, exist_ok=True)
    _write_tensor_csv(work / f"{prefix}_t1.csv", common, b1, c1, i1c, j1c, k1c, v1c)
    _write_tensor_csv(work / f"{prefix}_t2.csv", common, b2, c2, i2c, j2c, k2c, v2c)
    scala = _write_coupled_runner(
        work,
        tensor1_csv=f"{prefix}_t1.csv",
        tensor2_csv=f"{prefix}_t2.csv",
        dims1=dims1,
        dims2=dims2,
        rank=rank,
        max_iter=max(1, int(n_iter)),
        print_every=print_every,
        prefix=prefix,
        share_time=share_time,
    )
    _run_scala(work, scala, "HeatCoupledAlsRunner", Path(lib_dir or (work / "lib")))

    d10, d11, d12 = dims1
    d20, d21, d22 = dims2
    A = _explicit_to_matrix(pd.read_csv(work / f"{prefix}_t1_{d10}_explicit.csv"), common, rank)
    B = _explicit_to_matrix(pd.read_csv(work / f"{prefix}_t1_{d11}_explicit.csv"), list(b1), rank)
    C = _explicit_to_matrix(pd.read_csv(work / f"{prefix}_t1_{d12}_explicit.csv"), list(c1), rank)
    # USER partagé : moyenne des deux bras — aligner le signe par rang
    A2 = _explicit_to_matrix(pd.read_csv(work / f"{prefix}_t2_{d20}_explicit.csv"), common, rank)
    arm_cos = []
    for r in range(rank):
        if float(np.dot(A[:, r], A2[:, r])) < 0:
            A2[:, r] *= -1
        n1 = float(np.linalg.norm(A[:, r]))
        n2 = float(np.linalg.norm(A2[:, r]))
        if n1 > 1e-12 and n2 > 1e-12:
            arm_cos.append(float(np.dot(A[:, r], A2[:, r]) / (n1 * n2)))
        else:
            arm_cos.append(0.0)
    A = 0.5 * (A + A2)
    D = _explicit_to_matrix(pd.read_csv(work / f"{prefix}_t2_{d21}_explicit.csv"), list(b2), rank)
    E = _explicit_to_matrix(pd.read_csv(work / f"{prefix}_t2_{d22}_explicit.csv"), list(c2), rank)
    if share_time:
        # TEMPS partagé : moyenne C/E après alignement de signe
        for r in range(rank):
            if float(np.dot(C[:, r], E[:, r])) < 0:
                E[:, r] *= -1
        C = 0.5 * (C + E)
        E = C.copy()
        c2 = list(c1)
    lam_df = pd.read_csv(work / f"{prefix}_lambdas.csv")
    lambdas = np.zeros(rank, dtype=np.float64)
    for r, v in zip(lam_df["rank"].astype(int), lam_df["lambda"].astype(float)):
        if 0 <= r < rank:
            lambdas[r] = float(v)
    return {
        "users": common,
        "A": A,
        "mid1": b1,
        "B": B,
        "day1": c1,
        "C": C,
        "mid2": b2,
        "D": D,
        "day2": c2,
        "E": E,
        "lambdas": lambdas,
        "arm_cos": arm_cos,
        "share_time": share_time,
    }


def mulot_available() -> bool:
    return bool(_find_java() and _find_scala_cli())

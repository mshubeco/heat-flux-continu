# -*- coding: utf-8 -*-
"""Attache des publications corpus aux composantes CP (acteurs retenus + objets MID).

Les acteurs sous le seuil d’ordre de grandeur (users_excluded) restent hors analyses pubs.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent

from build_explorer import (  # noqa: E402
    DEFAULT_CSV,
    PHASES,
    _id_str,
    entities_below_magnitude,
    log,
    normalize_url,
    parse_hashtags,
    snowflake_created_at,
)

_WORD_RE = re.compile(r"[a-zàâäéèêëïîôùûüçœæ0-9]{2,}", re.I)


def _engagement(row) -> int:
    return int(
        (row.get("like_count") or 0)
        + (row.get("retweet_count") or 0)
        + (row.get("reply_count") or 0)
        + (row.get("quote_count") or 0)
    )


def _mid_kind(key: str) -> str:
    if key in {"uut", "coupled_ucd_uut"} or key.endswith("_uut"):
        return "rt_target"
    if "uurlt" in key or key in {"uurlt", "uurlt_orig", "umedurl_orig"}:
        return "url"
    if "uudom" in key:
        return "domain"
    if "uht" in key or key in {"ubio_ht"}:
        return "hashtag"
    if "ubigram" in key or "utrigram" in key or key in {"ubio", "ucdng", "uname"}:
        return "ngram"
    if "ucort" in key:
        return "status"
    if "umed" in key:
        return "media"
    if key in {"ucd", "ucdrt"}:
        return "creation"
    return "generic"


def _ngram_tokens(mid: str) -> list[str]:
    return [t for t in str(mid).replace("_", " ").lower().split() if len(t) >= 2]


def _text_has_ngram(text: str, tokens: list[str]) -> bool:
    if not tokens or not text:
        return False
    low = text.lower()
    return all(tok in low for tok in tokens)


def _pub_record(row: dict, *, matched: list[str] | None = None, source: str = "actor") -> dict:
    tid = _id_str(row.get("tweet_id"))
    uid = _id_str(row.get("user_id"))
    sn = str(row.get("user_screen_name") or uid).lstrip("@")
    typ = str(row.get("tweet_type") or "").lower()
    text = str(row.get("text") or "")
    created = row.get("created_at")
    if hasattr(created, "isoformat"):
        created_s = created.strftime("%Y-%m-%d %H:%M")
    else:
        created_s = str(created)[:16].replace("T", " ")
    urls = []
    norm = normalize_url(str(row.get("tweet_url_url") or ""))
    if norm:
        urls.append(norm)
    tags = parse_hashtags(row.get("hashtag"))
    return {
        "tweet_id": tid,
        "user_id": uid,
        "screen_name": sn,
        "label": f"@{sn}",
        "created_at": created_s,
        "tweet_type": typ or "unknown",
        "is_rt": typ == "retweet",
        "text": text[:800],
        "like_count": int(row.get("like_count") or 0),
        "retweet_count": int(row.get("retweet_count") or 0),
        "reply_count": int(row.get("reply_count") or 0),
        "quote_count": int(row.get("quote_count") or 0),
        "engagement": _engagement(row),
        "urls": urls[:3],
        "hashtags": tags[:8],
        "media_type": str(row.get("media_type") or "") or None,
        "matched_objects": matched or [],
        "source": source,
        "x_url": f"https://x.com/{sn}/status/{tid}" if tid else None,
    }


def _ensure_users_excluded(mod: dict, out_dir: Path) -> None:
    """Reconstruit users_excluded depuis user_explicit.csv si absent."""
    key = mod["key"]
    fac = out_dir / key / "user_explicit.csv"
    # facteur USER aussi dans _mulot pour couplés
    if not fac.is_file():
        alt = out_dir / "_mulot" / key / f"{key}_t1_user_explicit.csv"
        if alt.is_file():
            fac = alt
        else:
            alt2 = out_dir / "_mulot" / key / f"{key}_user_explicit.csv"
            fac = alt2 if alt2.is_file() else fac
    if not fac.is_file():
        for c in mod.get("components") or []:
            c.setdefault("users_excluded", [])
        return

    df = pd.read_csv(fac, dtype={"entity": str})
    users = sorted(df["entity"].astype(str).unique().tolist())
    ranks = sorted(int(x) for x in df["rank"].unique().tolist())
    idx = {u: i for i, u in enumerate(users)}
    A = np.zeros((len(users), max(ranks) + 1 if ranks else 1), dtype=float)
    for ent, r, v in zip(df["entity"], df["rank"], df["value"]):
        A[idx[str(ent)], int(r)] = float(v)
    # Couplés : moyenne A_t1/A_t2 avec alignement de signe (comme mulot_backend)
    if key.startswith("coupled") and fac.name.endswith("_t1_user_explicit.csv"):
        t2 = fac.with_name(fac.name.replace("_t1_user_explicit.csv", "_t2_user_explicit.csv"))
        if t2.is_file():
            df2 = pd.read_csv(t2, dtype={"entity": str})
            A2 = np.zeros_like(A)
            for ent, r, v in zip(df2["entity"], df2["rank"], df2["value"]):
                i = idx.get(str(ent))
                rr = int(r)
                if i is not None and 0 <= rr < A2.shape[1]:
                    A2[i, rr] = float(v)
            for rr in range(A.shape[1]):
                if float(np.dot(A[:, rr], A2[:, rr])) < 0:
                    A2[:, rr] *= -1
            A = 0.5 * (A + A2)

    sn = {}
    for c in mod.get("components") or []:
        for u in (c.get("users") or []) + (c.get("users_excluded") or []):
            sn[u["id"]] = str(u.get("label") or u["id"]).lstrip("@")

    for c in mod.get("components") or []:
        if c.get("users_excluded"):
            continue
        # mulot_rank = rang CSV d’origine (après tri |λ| affichage ≠ id-1)
        r = c.get("mulot_rank")
        if r is None:
            r = (c.get("metrics") or {}).get("mulot_rank")
        if r is None:
            r = int(c["id"]) - 1
        r = int(r)
        if r < 0 or r >= A.shape[1]:
            c["users_excluded"] = []
            continue
        retained = {u["id"] for u in (c.get("users") or [])}
        excl = []
        for raw in entities_below_magnitude(users, A, r, max_n=25):
            if raw["id"] in retained:
                continue
            row = {
                "id": raw["id"],
                "label": "@" + sn.get(raw["id"], raw["id"]).lstrip("@"),
                "w": float(raw["w"]),
                "below_magnitude": True,
                "n_tweets": 0,
                "n_rt": 0,
                "n_orig": 0,
                "share_rt": 0.0,
                "bio": "",
                "top_rt_targets": [],
                "top_mentions": [],
                "top_hashtags": [],
                "top_urls": [],
                "top_domains": [],
            }
            created = snowflake_created_at(raw["id"], min_year=2006)
            if created:
                row["account_created_at"] = created.strftime("%Y-%m-%d %H:%M:%S UTC")
            excl.append(row)
        c["users_excluded"] = excl


def attach_publications(
    out_dir: Path,
    *,
    csv_path: Path | None = None,
    phase: str = "P1",
    max_per_actor: int = 6,
    max_actor_pubs: int = 36,
    max_object_pubs: int = 28,
    keys: list[str] | None = None,
) -> None:
    out_dir = Path(out_dir)
    payload_path = out_dir / "payload.json"
    cfg_path = out_dir / "pipeline_config.json"
    if not payload_path.is_file():
        raise SystemExit(f"payload.json introuvable dans {out_dir}")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}
    csv_path = Path(csv_path or cfg.get("csv") or DEFAULT_CSV)
    phase = str(cfg.get("phase") or phase)
    t0, t1, _ = PHASES[phase]
    t0_ts = pd.Timestamp(t0, tz="UTC")
    t1_ts = pd.Timestamp(t1, tz="UTC")

    data = json.loads(payload_path.read_text(encoding="utf-8"))
    mods = data.get("modalities") or []
    if keys:
        want = set(keys)
        mods = [m for m in mods if m["key"] in want]

    for m in mods:
        _ensure_users_excluded(m, out_dir)

    # Index besoins : user_ids retenus + mids par composante
    need_users: set[str] = set()
    # (mod, comp, kind, retained_users, mids)
    comp_specs: list[tuple] = []
    for m in mods:
        kind = _mid_kind(m["key"])
        for c in m.get("components") or []:
            retained = [u for u in (c.get("users") or []) if not u.get("below_magnitude")]
            for u in retained:
                need_users.add(str(u["id"]))
            mids = []
            for item in (c.get("mid") or [])[:12]:
                mids.append(
                    {
                        "id": str(item.get("id") or ""),
                        "label": str(item.get("label") or item.get("id") or ""),
                    }
                )
            for item in (c.get("mid2") or [])[:8]:
                mids.append(
                    {
                        "id": str(item.get("id") or ""),
                        "label": str(item.get("label") or item.get("id") or ""),
                    }
                )
            comp_specs.append((m, c, kind, retained, mids))

    log(f"Attach pubs — {len(need_users)} acteurs retenus · scan {csv_path.name}")

    # Collecte : pubs par user + candidats objets
    by_user: dict[str, list[dict]] = defaultdict(list)
    # pour objets : stocker toutes pubs des need_users (on filtrera ensuite)
    all_rows: list[dict] = []

    usecols = [
        "tweet_id",
        "created_at",
        "text",
        "tweet_type",
        "user_id",
        "user_screen_name",
        "hashtag",
        "tweet_url_url",
        "retweeted_tweet_id",
        "media_type",
        "like_count",
        "retweet_count",
        "reply_count",
        "quote_count",
    ]
    n_kept = 0
    for chunk in pd.read_csv(csv_path, usecols=usecols, chunksize=200_000, low_memory=False):
        chunk["created_at"] = pd.to_datetime(chunk["created_at"], utc=True, errors="coerce")
        sub = chunk[(chunk["created_at"] >= t0_ts) & (chunk["created_at"] < t1_ts)]
        if sub.empty:
            continue
        sub = sub[sub["user_id"].map(lambda x: _id_str(x) in need_users)]
        if sub.empty:
            continue
        for _, row in sub.iterrows():
            rec = {
                "tweet_id": row["tweet_id"],
                "created_at": row["created_at"],
                "text": row["text"],
                "tweet_type": row["tweet_type"],
                "user_id": row["user_id"],
                "user_screen_name": row["user_screen_name"],
                "hashtag": row["hashtag"],
                "tweet_url_url": row["tweet_url_url"],
                "retweeted_tweet_id": row["retweeted_tweet_id"],
                "media_type": row.get("media_type"),
                "like_count": row.get("like_count") or 0,
                "retweet_count": row.get("retweet_count") or 0,
                "reply_count": row.get("reply_count") or 0,
                "quote_count": row.get("quote_count") or 0,
            }
            uid = _id_str(rec["user_id"])
            by_user[uid].append(rec)
            all_rows.append(rec)
            n_kept += 1
    log(f"  {n_kept:,} pubs collectées pour acteurs retenus")

    # Limite mémoire : top pubs / user
    for uid, rows in list(by_user.items()):
        rows.sort(key=lambda r: (_engagement(r), str(r.get("created_at") or "")), reverse=True)
        by_user[uid] = rows[:40]
    all_rows = [r for rows in by_user.values() for r in rows]

    for m, c, kind, retained, mids in comp_specs:
        retained_ids = [str(u["id"]) for u in retained]
        actor_pubs: list[dict] = []
        for uid in retained_ids:
            rows = by_user.get(uid) or []
            # priorité hors RT puis engagement
            orig = [r for r in rows if str(r.get("tweet_type") or "").lower() != "retweet"]
            rts = [r for r in rows if str(r.get("tweet_type") or "").lower() == "retweet"]
            picked = (orig[: max_per_actor] + rts[: max(0, max_per_actor - len(orig))])[:max_per_actor]
            for r in picked:
                actor_pubs.append(_pub_record(r, source="actor"))
            if len(actor_pubs) >= max_actor_pubs:
                break
        actor_pubs = actor_pubs[:max_actor_pubs]

        # Objets MID : match dans pubs des acteurs retenus uniquement
        mid_matchers = []
        for mid in mids:
            mid_id = mid["id"]
            if not mid_id:
                continue
            if kind == "url":
                mid_matchers.append((mid_id, mid["label"], "url", normalize_url(mid_id) or mid_id.lower()))
            elif kind == "domain":
                mid_matchers.append((mid_id, mid["label"], "domain", mid_id.lower()))
            elif kind == "hashtag":
                mid_matchers.append((mid_id, mid["label"], "hashtag", mid_id.lstrip("#").lower()))
            elif kind == "ngram":
                mid_matchers.append((mid_id, mid["label"], "ngram", _ngram_tokens(mid_id)))
            elif kind == "rt_target":
                mid_matchers.append((mid_id, mid["label"], "rt_target", mid_id))
            elif kind == "status":
                mid_matchers.append((mid_id, mid["label"], "status", mid_id))
            elif kind == "media":
                mid_matchers.append((mid_id, mid["label"], "media", mid_id.lower()))
            else:
                mid_matchers.append((mid_id, mid["label"], "generic", mid_id.lower()))

        object_pubs: list[dict] = []
        seen_tid: set[str] = set()
        for r in all_rows:
            uid = _id_str(r["user_id"])
            if uid not in set(retained_ids):
                continue
            matched = []
            text = str(r.get("text") or "")
            typ = str(r.get("tweet_type") or "").lower()
            url_n = normalize_url(str(r.get("tweet_url_url") or "")) or ""
            tags = {t.lower() for t in parse_hashtags(r.get("hashtag"))}
            for mid_id, lab, knd, needle in mid_matchers:
                ok = False
                if knd == "url" and url_n and (needle in url_n or url_n in str(needle)):
                    ok = True
                elif knd == "domain" and url_n and str(needle) in url_n:
                    ok = True
                elif knd == "hashtag" and needle in tags:
                    ok = True
                elif knd == "ngram" and isinstance(needle, list) and _text_has_ngram(text, needle):
                    ok = True
                elif knd == "media":
                    mt = str(r.get("media_type") or "").lower()
                    ok = bool(mt and (needle in mt or mt in str(needle)))
                elif knd == "status":
                    # RT du status, ou id dans texte
                    ok = _id_str(r.get("retweeted_tweet_id")) == mid_id or mid_id[-10:] in text
                elif knd == "rt_target":
                    # approx : mention / sn dans texte RT
                    lab_h = str(lab).lstrip("@").lower()
                    ok = lab_h and (f"@{lab_h}" in text.lower() or lab_h in text.lower())
                elif knd == "generic":
                    ok = str(needle) in text.lower()
                if ok:
                    matched.append(lab or mid_id)
            if not matched:
                continue
            tid = _id_str(r.get("tweet_id"))
            if tid in seen_tid:
                continue
            seen_tid.add(tid)
            object_pubs.append(_pub_record(r, matched=matched[:4], source="object"))
            if len(object_pubs) >= max_object_pubs * 3:
                break
        object_pubs.sort(key=lambda p: p["engagement"], reverse=True)
        object_pubs = object_pubs[:max_object_pubs]

        c["pubs"] = {
            "actors": actor_pubs,
            "objects": object_pubs,
            "meta": {
                "status": "ok",
                "n_retained_actors": len(retained_ids),
                "n_excluded_actors": len(c.get("users_excluded") or []),
                "max_per_actor": max_per_actor,
                "note": "Pubs limitées aux acteurs retenus (ordre de grandeur) ; exclus grisés hors analyses.",
            },
        }

    # Les dicts dans mods sont les mêmes références que data["modalities"]
    payload_path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    # data.js
    data_js = out_dir / "data.js"
    hour_blob = ""
    if data_js.is_file():
        txt = data_js.read_text(encoding="utf-8")
        if "window.HEAT_CP_HOUR" in txt:
            hour_blob = "\n" + txt[txt.index("window.HEAT_CP_HOUR") :]
    # Si ce run est hour, écrire HEAT_CP seulement (fusion faite côté day)
    is_hour = str(cfg.get("time_bin") or "") == "hour"
    if is_hour:
        data_js.write_text(
            "window.HEAT_CP = " + json.dumps(data, ensure_ascii=False) + ";\n",
            encoding="utf-8",
        )
    else:
        data_js.write_text(
            "window.HEAT_CP = " + json.dumps(data, ensure_ascii=False) + ";" + hour_blob,
            encoding="utf-8",
        )
    log(f"Attach pubs OK → {payload_path}")


def main():
    p = argparse.ArgumentParser(description="Attache publications aux composantes CP")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    p.add_argument("--phase", default="P1")
    p.add_argument("--keys", type=str, default="", help="Clés modalités (virgules)")
    args = p.parse_args()
    keys = [k.strip() for k in (args.keys or "").split(",") if k.strip()] or None
    attach_publications(args.out, csv_path=args.csv, phase=args.phase, keys=keys)
    try:
        from build_rapport import write_reports

        write_reports(args.out)
    except Exception as e:
        log(f"rapports: {e}")


if __name__ == "__main__":
    main()

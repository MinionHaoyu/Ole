from pathlib import Path
import requests

BASE = "https://openboxing.org/api"
DB = Path(__file__).with_name("bcdi.db")


def fetch():
    data = {}
    for key in ("champions", "reigns", "bouts"):
        url = f"{BASE}/{key}/all/index.json"
        try:
            response = requests.get(url, timeout=45)
            response.raise_for_status()
            rows = response.json()
            if not isinstance(rows, list) or not rows:
                raise ValueError("Expected a nonempty array")
        except (requests.RequestException, ValueError) as error:
            raise RuntimeError(f"{url}: {error}") from error
        data[key] = rows
        print(key, len(rows))
    return data

import sqlite3
import tempfile
from contextlib import closing
from datetime import date, datetime, timezone
import pandas as pd
import numpy as np


def clean(data, day):
    def frame(key, primary):
        df = pd.json_normalize(data[key])
        df[primary] = pd.to_numeric(df[primary], errors="coerce").astype("Int64")
        print(key, "missing IDs", df[primary].isna().sum(),
              "duplicates", df[primary].duplicated().sum())
        return df.dropna(subset=[primary]).drop_duplicates(primary).reset_index(drop=True)

    def name(df, prefix=""):
        return (df[prefix+"name.first"].fillna("") + " " +
                df[prefix+"name.last"].fillna("")).str.split().str.join(" ")

    def belt(t):
        return (t["org"]["name"]["abbreviation"].strip().upper(),
                t["weight"]["class"].strip())

    c = frame("champions", "championId")
    champions = pd.DataFrame(dict(id=c.championId, name=name(c), born=c.born))
    r = frame("reigns", "reign_id")
    start = pd.to_datetime(r["period.begins"], errors="coerce")
    end = pd.to_datetime(r["period.ends"], errors="coerce")
    current = r["period.current"]
    end = end.mask(current & r["period.ends"].isna(), day).clip(upper=day)
    reigns = pd.DataFrame(dict(id=r.reign_id, cid=r["champion.championId"],
        org=r["title.org.name.abbreviation"].str.strip().str.upper(),
        division=r["title.weight.class"].str.strip(), start=start, end=end, current=current))
    reigns = reigns.dropna().loc[lambda x: x.start <= x.end]
    print("invalid or future reigns", len(r)-len(reigns))
    b = frame("bouts", "boutId")
    b["date"] = pd.to_datetime(b.date, errors="coerce")
    valid = b.status.eq("FINISHED") & b.date.le(day)
    print("unfinished, invalid date or future", (~valid).sum())
    b = b[valid]
    good = b["result.winner"].isin(["BOXER A","BOXER B","DRAW","NO CONTEST"]) & b["result.methodOfVictory"].notna()
    print("invalid result IDs", b.loc[~good,"boutId"].tolist())
    b = b[good]
    bouts = pd.DataFrame(dict(id=b.boutId, date=b.date, status=b.status,
        winner=b["result.winner"], method=b["result.methodOfVictory"],
        rounds=b["result.totalRounds"].astype("Int64"), weight=b["weight.class"]))
    for side in "AB":
        prefix = f"boxers.boxer{side}."
        bouts[side] = b[prefix+"championId"].astype("Int64")
        bouts["name"+side] = name(b, prefix)
    print("missing opponent IDs", bouts[["A","B"]].isna().sum().to_dict())
    titles = b[["boutId","titles"]].explode("titles")
    titles[["org","division"]] = titles.pop("titles").apply(belt).tolist()
    return dict(champions=champions, reigns=reigns, bouts=bouts, titles=titles.drop_duplicates())


def score(reigns, bouts, titles, champions):
    r = reigns.sort_values(["cid","start"]).copy()
    latest = r.groupby("cid").end.cummax()
    previous = latest.groupby(r.cid).shift()
    r["days"] = (r.end - pd.concat([previous,r.start], axis=1).max(axis=1)).dt.days.clip(lower=0)
    tenure = r.groupby("cid").agg(days=("days","sum"), divisions=("division","nunique"))
    tenure["years"] = tenure.days / 365.25

    fights = bouts[bouts.winner.ne("NO CONTEST")].melt(
        id_vars=["id","date","winner","method"], value_vars=["A","B"],
        var_name="side", value_name="cid").dropna(subset=["cid"])
    fights["win"] = fights.winner.eq("BOXER "+fights.side)
    fights["draw"] = fights.winner.eq("DRAW")
    fights["finish"] = fights.win & fights.method.isin(["KO","TKO","RTD"])
    matched = fights[fights.win].merge(titles,left_on="id",right_on="boutId").merge(
        r.drop(columns="id"),on=["cid","org","division"])
    defenses = matched.query("start < date <= end").groupby("cid").id.nunique()
    s = fights.groupby("cid").agg(wins=("win","sum"), draws=("draw","sum"),
        finishes=("finish","sum"), fights=("id","size")).join(tenure)
    s["losses"] = s.fights-s.wins-s.draws
    s["defenses"] = defenses.reindex(s.index, fill_value=0)
    s["win_rate"] = s.wins/s.fights
    s["finish_rate"] = s.finishes/s.wins
    fields = ["defenses","win_rate","years","finish_rate","divisions"]
    points = [k+"_pts" for k in fields]
    s[points] = np.minimum(s[fields].to_numpy(dtype=float)/[12,.85,10,.6,4],1)*[25,25,25,15,10]
    s["bcdi"] = s[points].sum(axis=1,min_count=5)
    return s.reset_index()


def build(data, as_of=None, path=DB):
    day = pd.Timestamp(as_of or date.today())
    tables = clean(data,day)
    tables["scores"] = score(**tables)
    tables["meta"] = pd.DataFrame([dict(as_of=str(day.date()), version="V1.0",
        updated=datetime.now(timezone.utc).isoformat())])
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        tmp = Path(folder)/"snapshot.db"
        with closing(sqlite3.connect(tmp)) as db:
            db.execute("PRAGMA foreign_keys=ON")
            for key, df in tables.items():
                if df.empty:
                    raise ValueError(key)
                cols = []
                for col, dtype in df.dtypes.items():
                    kind = "INTEGER" if dtype.kind in "iub" else "REAL" if dtype.kind=="f" else "TEXT"
                    ref = " REFERENCES boxing_champions(id)" if col in ("cid","A","B") else " REFERENCES boxing_bouts(id)" if col=="boutId" else ""
                    cols.append(f'"{col}" {kind}{ref}')
                pk = dict(scores="cid",titles="boutId,org,division",meta="as_of").get(key,"id")
                db.execute(f"CREATE TABLE boxing_{key} ({','.join(cols)}, PRIMARY KEY ({pk}))")
                df.to_sql("boxing_"+key,db,index=False,if_exists="append")
                count = db.execute(f"SELECT count(*) FROM boxing_{key}").fetchone()[0]
                if count != len(df):
                    raise ValueError(key)
                print(key,count)
            if not tables["scores"].bcdi.notna().any():
                raise ValueError("No eligible champions")
        tmp.replace(path)


if __name__ == "__main__":
    build(fetch())

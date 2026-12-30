"""How alike are the genes of human beings and animals?

Takes the protein-coding genes in 40 stretches of the human genome, chosen at random (seed 1),
asks the public Ensembl database (rest.ensembl.org) for the matching gene in other animals, and
compares the proteins letter by letter. Writes gene_compare.json and gene_compare.csv.

Usage: python gene_compare.py
"""
import csv, json, pathlib, random, statistics, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
API = "https://rest.ensembl.org"
SPECIES = {"pan_troglodytes": "Chimpanzee", "gorilla_gorilla": "Gorilla", "macaca_mulatta": "Rhesus monkey",
           "canis_lupus_familiaris": "Dog", "bos_taurus": "Cow", "mus_musculus": "Mouse",
           "gallus_gallus": "Chicken", "danio_rerio": "Zebrafish"}

def get(path):
    for attempt in range(5):
        try:
            req = urllib.request.Request(API + path, headers={"Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(req, timeout=40))
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            time.sleep(float(e.headers.get("Retry-After", 1)) + attempt)
        except Exception:
            time.sleep(1 + attempt)
    return None

def main():
    random.seed(1)
    lengths = {r["name"]: r["length"] for r in get("/info/assembly/homo_sapiens")["top_level_region"]
               if r["name"].isdigit()}
    chroms = sorted(lengths, key=int)
    regions = []
    for _ in range(40):
        c = random.choices(chroms, [lengths[x] for x in chroms])[0]
        s = random.randrange(1, lengths[c] - 2_000_000)
        regions.append(f"{c}:{s}-{s + 1_999_999}")
    with ThreadPoolExecutor(4) as ex:
        found = list(ex.map(lambda r: get(f"/overlap/region/human/{r}?feature=gene;biotype=protein_coding"), regions))
    failed_regions = sum(f is None for f in found)
    genes = {g["id"]: g.get("external_name") or g["id"] for f in found for g in (f or [])}
    q = ";".join("target_species=" + s for s in SPECIES)
    with ThreadPoolExecutor(6) as ex:
        res = dict(zip(genes, ex.map(lambda g: get(f"/homology/id/human/{g}?type=orthologues;sequence=protein;aligned=1;{q}"), genes)))
    rows, no_answer = [], 0
    for g, name in genes.items():
        d = res[g]
        if d is None or not d.get("data"):
            no_answer += 1
            continue
        row = {"gene": name, "id": g}
        for h in d["data"][0]["homologies"]:
            if h["type"] != "ortholog_one2one":
                continue
            a, b = h["source"]["align_seq"], h["target"]["align_seq"]
            both = [(x, y) for x, y in zip(a, b) if x != "-" and y != "-"]
            if both:                                 # identity over the letters present in both
                row[h["target"]["species"]] = round(100 * sum(x == y for x, y in both) / len(both), 2)
        rows.append(row)
    out = {"regions": regions, "failed_regions": failed_regions, "genes": len(genes), "no_answer": no_answer, "species": {}}
    for s, label in SPECIES.items():
        v = [r[s] for r in rows if s in r]
        out["species"][label] = {"matched": len(v), "median": round(statistics.median(v), 1),
            "mean": round(statistics.mean(v), 1), "identical": sum(x == 100 for x in v)}
    (HERE / "gene_compare.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    with open(HERE / "gene_compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["gene", "id", *SPECIES]); w.writeheader(); w.writerows(rows)
    print(json.dumps({k: v for k, v in out.items() if k != "regions"}, indent=1))

if __name__ == "__main__":
    main()

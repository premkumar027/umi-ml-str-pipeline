from pathlib import Path
import pickle
import pandas as pd

PKL_PATH = Path("data/raw/Yeast_STRs_5m_6d_4t.pickle")
OUT_CSV  = Path("data/derived/str_loci.csv")

def parse_ann(ann_str):
    # Example: "285-290-5C"
    # We'll treat the last token as "motif descriptor"
    if not isinstance(ann_str, str):
        return None
    parts = ann_str.split("-")
    return parts[-1] if len(parts) >= 3 else ann_str

def main():
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)

    with open(PKL_PATH, "rb") as f:
        obj = pickle.load(f)

    ref_str = obj["ref_str"]  # chrom -> list[range]
    ann = obj["str_region_annotation"]  # chrom -> dict[range] = "start-end-motif"

    rows = []
    for chrom, regions in ref_str.items():
        ann_chr = ann.get(chrom, {})
        for r in regions:
            start = int(r.start)
            end = int(r.stop)  # exclusive

            ann_val = ann_chr.get(r, None)
            motif = parse_ann(ann_val)

            locus_id = f"{chrom}:{start}-{end}"  # stable ID matching your coordinate convention

            rows.append({
                "locus_id": locus_id,
                "chrom": chrom,
                "start": start,
                "end": end,
                "motif": motif,
                "annotation_raw": ann_val,
                "len_bp": end - start
            })

    df = pd.DataFrame(rows)
    df.to_csv(OUT_CSV, index=False)  # avoids writing the DataFrame index as a column [web:120]
    print("Wrote:", OUT_CSV, "rows:", len(df))
    print(df.head(5))

if __name__ == "__main__":
    main()

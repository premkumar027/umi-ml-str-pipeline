from pathlib import Path
import pickle
import pandas as pd

PKL_PATH = Path("data/raw/Yeast_STRs_5m_6d_4t.pickle")

def load_pickle(path: Path):
    # pickle.load requires a binary file object opened in 'rb' mode. [web:7]
    with open(path, "rb") as f:
        obj = pickle.load(f)
    return obj

# Add under obj = load_pickle(...)
obj = load_pickle(PKL_PATH)
top = obj
print("Top keys:", list(top.keys()))

for k in top.keys():
    v = top[k]
    print(f"\n### KEY = {k}")
    print("type:", type(v))
    if isinstance(v, dict):
        print("dict len:", len(v))
        kk = list(v.keys())[:5]
        print("first keys:", kk)
        if kk:
            example = v[kk[0]]
            print("example value type:", type(example))
            if isinstance(example, list):
                print("example list len:", len(example))
                if len(example) > 0:
                    print("example[0] type:", type(example[0]))
                    print("example[0] preview:", example[0])
            elif isinstance(example, dict):
                inner_keys = list(example.keys())[:10]
                print("example dict keys (first 10):", inner_keys)


def describe(obj, label="obj"):
    print(f"\n=== {label} ===")
    print("type:", type(obj))

    if isinstance(obj, pd.DataFrame):
        print("DataFrame shape:", obj.shape)
        print("Columns (first 50):", list(obj.columns)[:50])
        print(obj.head(3))

    elif isinstance(obj, dict):
        keys = list(obj.keys())
        print("dict len:", len(keys))
        print("keys preview (first 30):", keys[:30])
        if keys:
            k0 = keys[0]
            v0 = obj[k0]
            print("first key type:", type(k0))
            print("first value type:", type(v0))

    elif isinstance(obj, (list, tuple)):
        print("len:", len(obj))
        if len(obj) > 0:
            print("first element type:", type(obj[0]))

    else:
        attrs = [a for a in dir(obj) if not a.startswith("_")]
        print("public attrs (first 40):", attrs[:40])

def try_dataframe(obj):
    # pandas.read_pickle can also load pickles, but we already loaded; this is conversion. [web:44]
    if isinstance(obj, pd.DataFrame):
        return obj

    if isinstance(obj, dict):
        vals = list(obj.values())
        if vals and isinstance(vals[0], dict):
            return pd.DataFrame(vals)
        try:
            return pd.DataFrame(obj)
        except Exception:
            return None

    if isinstance(obj, (list, tuple)) and obj and isinstance(obj[0], dict):
        return pd.DataFrame(obj)

    return None

def main():
    if not PKL_PATH.exists():
        raise FileNotFoundError(f"Not found: {PKL_PATH}")

    print("Loading:", PKL_PATH)
    obj = load_pickle(PKL_PATH)
    describe(obj, "pickle_obj")

    # Go one level deeper for common container patterns
    if isinstance(obj, dict) and len(obj) > 0:
        k0 = next(iter(obj.keys()))
        describe(obj[k0], "pickle_obj[first_value]")

    if isinstance(obj, (list, tuple)) and len(obj) > 0:
        describe(obj[0], "pickle_obj[first_element]")

    df = try_dataframe(obj)
    if df is not None:
        print("\n=== auto DataFrame conversion worked ===")
        print("shape:", df.shape)
        print("columns (first 50):", list(df.columns)[:50])
        print(df.head(3))
    else:
        print("\n=== auto DataFrame conversion did NOT work ===")
        print("Likely custom STR-Finder object structure; will extract via attributes/keys.")

if __name__ == "__main__":
    main()

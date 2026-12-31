from collections import Counter
import hashlib
from rendezvous import placement, churn

def main():
    keys=[f"cache/{i:05d}" for i in range(20000)]
    base={"a":1,"b":2,"c":1,"d":1}
    original=placement(keys,base,2)
    expanded=placement(keys,{**base,"e":1},2)
    reduced=placement(keys,{k:v for k,v in base.items() if k!="c"},2)
    counts=Counter(v[0] for v in original.values())
    print("Primary distribution:",{k:round(v/len(keys),4) for k,v in sorted(counts.items())})
    print("Add equal-capacity node:",churn(original,expanded))
    print("Remove node c:",churn(original,reduced))
    modulo_before={k:(list(base)[int.from_bytes(hashlib.blake2b(k.encode(),digest_size=8).digest(),"big")%4],) for k in keys}
    modulo_after={k:(list({**base,"e":1})[int.from_bytes(hashlib.blake2b(k.encode(),digest_size=8).digest(),"big")%5],) for k in keys}
    print("Modulo baseline (primary only):",churn(modulo_before,modulo_after)["primary"])
if __name__ == "__main__":
    main()

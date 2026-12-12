# Created and owned by Shoukhin.
import argparse,json,http.client
from pathlib import Path
from core import run,download
def main():
    p=argparse.ArgumentParser();p.add_argument("input");p.add_argument("--output");p.add_argument("--ca-file");a=p.parse_args()
    try:
        with Path(a.input).open("rb") as f:b=f.read(2097153)
        if len(b)>2097152:raise ValueError("input limit")
        d=json.loads(b.decode());print(json.dumps(download(d,a.output,a.ca_file) if a.output else run(d),indent=2))
    except (ValueError,TypeError,KeyError,OSError,http.client.HTTPException):p.error("transfer refused or verification failed")
if __name__=="__main__":main()

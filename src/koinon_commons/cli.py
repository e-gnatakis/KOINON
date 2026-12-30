"""One bounded request on stdin; one result on stdout, no caller data logging."""
import sys
from .core import MAX_BYTES, evaluate

def main():
    out = evaluate(sys.stdin.buffer.read(MAX_BYTES+1))
    sys.stdout.buffer.write(out+b'\n'); sys.stdout.buffer.flush()
    return 0 if b'"ok":true' in out else 2
if __name__ == '__main__': raise SystemExit(main())

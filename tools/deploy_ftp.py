"""Deploy src/ to InfinityFree htdocs/ over FTPS (FTP with TLS).

Usage (from the repository root):
    python3 tools/deploy_ftp.py if0_XXXXXXXX
The hosting-account password is asked interactively (getpass) and is never
stored, printed or committed. Host: ftpupload.net (InfinityFree).
"""
import ftplib
import getpass
import os
import ssl
import sys

HOST = "ftpupload.net"
REMOTE_ROOT = "htdocs"
LOCAL_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
SKIP = {".DS_Store"}
DEFAULT_FILES = ["index2.html"]  # placeholder page created by InfinityFree


def ensure_dir(ftp, path):
    try:
        ftp.mkd(path)
        print("  mkdir", path)
    except ftplib.error_perm:
        pass  # already exists


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 tools/deploy_ftp.py <ftp-username>")
    user = sys.argv[1]
    password = getpass.getpass("FTP password for %s: " % user)

    ctx = ssl.create_default_context()
    ftp = ftplib.FTP_TLS(HOST, context=ctx, timeout=60)
    try:
        ftp.login(user, password)
    except ssl.SSLError:
        sys.exit("TLS certificate check failed for %s, nothing uploaded." % HOST)
    ftp.prot_p()  # encrypt the data channel too
    password = None
    print("connected to", HOST, "over TLS")

    ftp.cwd(REMOTE_ROOT)
    for name in DEFAULT_FILES:
        try:
            ftp.delete(name)
            print("  deleted placeholder", name)
        except ftplib.error_perm:
            pass

    root = os.path.normpath(LOCAL_ROOT)
    count = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        rel = os.path.relpath(dirpath, root)
        if rel != ".":
            ensure_dir(ftp, rel.replace(os.sep, "/"))
        for name in sorted(filenames):
            if name in SKIP:
                continue
            local = os.path.join(dirpath, name)
            remote = name if rel == "." else rel.replace(os.sep, "/") + "/" + name
            with open(local, "rb") as fh:
                ftp.storbinary("STOR " + remote, fh)
            count += 1
            print("  uploaded", remote, os.path.getsize(local), "bytes")

    ftp.quit()
    print("done: %d files uploaded to %s/%s" % (count, HOST, REMOTE_ROOT))


if __name__ == "__main__":
    main()

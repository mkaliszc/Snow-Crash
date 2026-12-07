import re
import sys


def read_file(path):
    with open(path, "r") as f:
        return f.read()


def extract_classes(content):
    return re.findall(r"<class '([^']+)'>", content)


def search(classes, keyword):
    return [c for c in classes if keyword.lower() in c.lower()]


def main():
    content = read_file("a_check")
    classes = extract_classes(content)

    if len(sys.argv) < 2:
        print(f"{len(classes)} classe(s) au total :")
        for i, c in enumerate(classes, start=1):
            print(f"  [{i}] {c}")
        return

    keyword = sys.argv[1]
    matches = search(classes, keyword)

    if not matches:
        print(f"Aucun résultat pour '{keyword}'")
        return

    print(f"{len(matches)} résultat(s) pour '{keyword}' :")
    for c in matches:
        print(f"  {c}")


if __name__ == "__main__":
    main()

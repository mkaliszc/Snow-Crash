import sys


def read_file(path):
    with open(path, "r") as f:
        return f.read()


def search(content, keyword):
    matches = []
    for line in content.splitlines():
        if keyword.lower() in line.lower():
            matches.append(line.strip())
    return matches


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 search.py <mot_cle>")
        sys.exit(1)

    keyword = sys.argv[1]
    content = read_file("a_check")
    matches = search(content, keyword)

    if not matches:
        print(f"Aucun résultat pour '{keyword}'")
        return

    print(f"{len(matches)} résultat(s) pour '{keyword}' :")
    for line in matches:
        print(f"  {line}")


if __name__ == "__main__":
    main()

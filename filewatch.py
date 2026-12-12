
import hashlib

def hash_file(path):
    sha256 = hashlib.sha256()

    try:
        with open(path, "rb") as file:
            while True:
                chunk = file.read(4096)

                if not chunk:
                    break

                sha256.update(chunk)

        return sha256.hexdigest()

    except (FileNotFoundError, PermissionError, OSError) as error:
        print(f"Could not read {path}: {error}")
        return None


def main():
    from pathlib import Path

    folder = Path("test_folder")

    if not folder.is_dir():
        print("The test_folder directory was not found.")
        return

    files = sorted(
        path for path in folder.iterdir()
        if path.is_file()
    )

    if not files:
        print("No files found in test_folder.")
        return

    print("FILEWATCH - SHA-256 FILE HASHES")
    print("-" * 60)

    for path in files:
        digest = hash_file(path)

        if digest is not None:
            print(f"{path.name}: {digest}")


if __name__ == "__main__":
    main()





if __name__ == "__main__":
    main()
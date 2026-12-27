def parse_file(filepath: str) -> None:
    """Read and parse a map file."""
    nb_drones: int | None = None

    with open(filepath, "r", encoding="utf-8") as f:
        for line_num, raw_line in enumerate(f, start=1):
            line = raw_line.split("#", 1)[0].strip()
            if not line:
                continue

            if nb_drones is None:
                if not line.startswith("nb_drones:"):
                    raise ValueError(f"Line {line_num}: first line must be nb_drones")
                raw_val = line.split(":", 1)[1].strip()
                try:
                    val = int(raw_val)
                except ValueError:
                    raise ValueError(f"Line {line_num}: invalid nb_drones '{raw_val}'")
                if val <= 0:
                    raise ValueError(f"Line {line_num}: nb_drones must be > 0")
                nb_drones = val
                continue

            print(f"Parsed nb_drones = {nb_drones}")


if __name__ == "__main__":
    parse_file("/home/luli2/cloud/flyin/maps/easy/01_linear_path.txt")
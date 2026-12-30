from graph import Graph, Zone, Connection
import re


class Parser:
    """Parse map files into Graph objects."""

    def parse(self, filepath: str) -> Graph:
        """Read and parse a map file."""
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()

        for line_num, line in enumerate(lines, start=1):
            line = line.split("#", 1)[0].strip()

            if not line:
                continue

            prefix, sep, content = line.partition(":")

            if not sep:
                raise ValueError(
                    f"Line {line_num}: Missing colon"
                )

            prefix = prefix.strip()
            content = content.strip()

            if line_num == 1 and prefix != "nb_drones":
                raise ValueError("Line 1: Missing nb_drones")

            if prefix == "nb_drones":
                if line_num != 1:
                    raise ValueError(f"Line {line_num}: Unexpected nb_drones")

                try:
                    nb_drones = int(content)
                except ValueError:
                    raise ValueError(f"Line {line_num}: Invalid drone count")

                if nb_drones <= 0:
                    raise ValueError(f"Line {line_num}: Drone count must be positive")

            elif prefix in ("start_hub", "end_hub", "hub"):
                zone = self._parse_zone(content, line_num, prefix, nb_drones)

            elif prefix == "connection":
                pass

            else:
                raise ValueError(f"Line {line_num}: Unknown prefix")

    def _parse_zone(
            self, content: str, line_num: int, prefix: str, nb_drones: int
        ) -> Zone:
        """Parse and validate a zone definition."""
        pattern = (
            r"([^\s\[\]-]+)\s+([+-]?\d+)\s+([+-]?\d+)"
            r"(?:\s+\[([^\[\]]*)\])?"
        )

        match = re.fullmatch(pattern, content)

        if match is None:
            raise ValueError(f"Line {line_num}: Invalid zone format")

        name, x_str, y_str, metadata = match.groups()
        x, y = int(x_str), int(y_str)

        options: dict[str, str] = {
            "zone": "normal",
            "color": "none",
            "max_drones": "1",
        }

        seen: set[str] = set()

        if metadata is not None:
            for item in metadata.split():
                key, equal, value = item.partition("=")

                if not equal or not value or "=" in value:
                    raise ValueError(f"Line {line_num}: Invalid metadata")

                if key not in options:
                    raise ValueError(f"Line {line_num}: Unknown metadata key")

                if key in seen:
                    raise ValueError(f"Line {line_num}: Duplicate metadata key")

                seen.add(key)
                options[key] = value

        zone_type = options["zone"]
        color = options["color"]

        if zone_type not in ("normal", "blocked", "restricted", "priority"):
            raise ValueError(f"Line {line_num}: Invalid zone type")

        if prefix in ("start_hub", "end_hub"):
            max_drones = nb_drones
        else:
            try:
                max_drones = int(options["max_drones"])
            except ValueError:
                raise ValueError(f"Line {line_num}: Invalid capacity")

            if max_drones <= 0:
                raise ValueError(f"Line {line_num}: Capacity must be positive")

        return Zone(name, x, y, zone_type, color, max_drones)

if __name__ == "__main__":
    parse_file("/home/luli2/cloud/flyin/maps/easy/01_linear_path.txt")
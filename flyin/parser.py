from graph import Graph, Zone, Connection
import re


class Parser:
    """Parse map files into Graph objects."""

    def parse_file(self, filepath: str) -> Graph:
        """Read and parse a map file."""
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()

        graph: Graph | None = None
        seen_connections: set[frozenset[str]] = set()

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

            if prefix == "nb_drones":
                if graph is not None:
                    raise ValueError(f"Line {line_num}: Unexpected nb_drones")

                try:
                    nb_drones = int(content)
                except ValueError:
                    raise ValueError(f"Line {line_num}: Invalid drone count")

                if nb_drones <= 0:
                    raise ValueError(f"Line {line_num}: Drone count must be positive")

                graph = Graph(nb_drones, "", "")

            elif graph is None:
                raise ValueError(f"Line {line_num}: Missing nb_drones")

            elif prefix in ("start_hub", "end_hub", "hub"):
                zone = self._parse_zone(
                    content, line_num, prefix, graph.nb_drones
                )

                if zone.name in graph.zones:
                    raise ValueError(
                        f"Line {line_num}: Duplicate zone name"
                    )

                if prefix == "start_hub":
                    if graph.start:
                        raise ValueError(f"Line {line_num}: Duplicate start")
                    graph.start = zone.name

                elif prefix == "end_hub":
                    if graph.end:
                        raise ValueError(f"Line {line_num}: Duplicate end")
                    graph.end = zone.name

                graph.zones[zone.name] = zone

            elif prefix == "connection":
                connection = self._parse_connection(content, line_num)
                a, b = connection.zone1, connection.zone2

                if a not in graph.zones or b not in graph.zones:
                    raise ValueError(f"Line {line_num}: Undefined zone")

                key = frozenset((a, b))

                if key in seen_connections:
                    raise ValueError(f"Line {line_num}: Duplicate connection")

                seen_connections.add(key)
                graph.connections.append(connection)

            else:
                raise ValueError(f"Line {line_num}: Unknown prefix")

        if graph is None:
            raise ValueError("Line 1: Missing nb_drones")

        if not graph.start:
            raise ValueError(f"Line {line_num}End of file: Missing start_hub")

        if not graph.end:
            raise ValueError(f"Line {line_num}End of file: Missing end_hub")

        return graph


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

    def _parse_connection(self, content: str, line_num: int) -> Connection:
        """Parse and validate a connection definition."""
        pattern = (
            r"([^\s\[\]-]+)-([^\s\[\]-]+)"
            r"(?:\s+\[\s*max_link_capacity=([+-]?\d+)\s*\])?"
        )

        match = re.fullmatch(pattern, content)

        if match is None:
            raise ValueError(f"Line {line_num}: Invalid connection format")

        zone1, zone2, capacity_str = match.groups()
        capacity = 1 if capacity_str is None else int(capacity_str)

        if capacity <= 0:
            raise ValueError(f"Line {line_num}: Capacity must be positive")

        return Connection(zone1, zone2, capacity)


if __name__ == "__main__":
    print(Parser().parse_file("/home/luli2/cloud/flyin/maps/easy/03_basic_capacity.txt"))
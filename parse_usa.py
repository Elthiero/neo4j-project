import csv
import math


def euclidean_distance(x1, y1, x2, y2):
    """Calculate Euclidean distance between two points"""
    return math.sqrt((float(x2) - float(x1)) ** 2 + (float(y2) - float(y1)) ** 2)


def parse_usa_corrected(input_file, nodes_out, edges_out):
    vertices = {}  # Dictionary: node_id -> (x, y)

    with open(input_file, "r") as f:
        # Read header
        line = f.readline().strip()
        while line == "":
            line = f.readline().strip()
        n_nodes, n_edges = map(int, line.split())
        print(f"Reading {n_nodes} nodes and {n_edges} edges...")

        # Read all vertices into dictionary keyed by ID
        vertices_list = []
        for _ in range(n_nodes):
            parts = f.readline().strip().split()
            if len(parts) != 3:
                continue
            nid = parts[0]  # Node ID as string (e.g., "727")
            x = float(parts[1])
            y = float(parts[2])
            vertices[nid] = (x, y)  # Store by ID
            vertices_list.append((nid, x, y))

        print(f"Loaded {len(vertices)} vertices")

        # Write nodes.csv
        with open(nodes_out, "w", newline="") as nf:
            node_writer = csv.writer(nf)
            node_writer.writerow(["id", "x", "y"])
            for nid, x, y in vertices_list:
                node_writer.writerow([nid, x, y])

        # Write edges.csv with correct distance
        with open(edges_out, "w", newline="") as ef:
            edge_writer = csv.writer(ef)
            edge_writer.writerow(["start_id", "end_id", "type", "distance"])

            edge_count = 0
            while edge_count < n_edges:
                line = f.readline().strip()
                if not line:
                    continue
                parts = line.split()
                if len(parts) == 2:
                    src = parts[0]  # Source node ID
                    tgt = parts[1]  # Target node ID

                    # Look up coordinates by node ID
                    x1, y1 = vertices[src]
                    x2, y2 = vertices[tgt]

                    # Calculate Euclidean distance
                    dist = euclidean_distance(x1, y1, x2, y2)

                    edge_writer.writerow([src, tgt, "ROAD", round(dist, 6)])
                    edge_count += 1

                    # Progress update
                    if edge_count % 20000 == 0:
                        print(f"  Processed {edge_count}/{n_edges} edges...")

        print(f"\nSuccessfully processed:")
        print(f"  - {n_nodes} nodes written to {nodes_out}")
        print(f"  - {n_edges} edges written to {edges_out}")


if __name__ == "__main__":
    parse_usa_corrected("data/usa.txt", "data/nodes.csv", "data/edges.csv")

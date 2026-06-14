# Neo4J: US Road Network – Analytics Report

**GitHub Repository:** [https://github.com/Elthiero/neo4j-project](https://github.com/Elthiero/neo4j-project)

---

## Data Loading

### Setup

We are using docker for Neo4j.

Copy CSV files to Neo4j import directory (Docker):

```bash
docker cp data/nodes.csv neo4j:/import/
docker cp data/edges.csv neo4j:/import/
```

### Cypher Queries

```cypher
// Create unique constraint
CREATE CONSTRAINT FOR (i:Intersection) REQUIRE i.id IS UNIQUE;

// Load nodes
LOAD CSV WITH HEADERS FROM 'file:///import/nodes.csv' AS row
MERGE (i:Intersection {id: toInteger(row.id)})
ON CREATE SET 
  i.location = point({x: toFloat(row.x), y: toFloat(row.y)}),
  i.raw_x = toFloat(row.x),
  i.raw_y = toFloat(row.y);

// Load edges
LOAD CSV WITH HEADERS FROM 'file:///import/edges.csv' AS row
MATCH (startNode:Intersection {id: toInteger(row.start_id)})
MATCH (endNode:Intersection {id: toInteger(row.end_id)})
MERGE (startNode)-[r:ROAD]->(endNode)
ON CREATE SET 
  r.distance = toFloat(row.distance);
```

**Output:**

| Nodes Loaded | Edges Loaded |
|--------------|---------------|
| 87,575       | 121,961       |

*![Data Loading Screenshot](screenshots/loading.png)*

---

## Task 1: Total Number of Intersections and Roads

**Explanation:** Counts all `Intersection` nodes and `ROAD` relationships.

**Cypher Query:**

```cypher
MATCH (i:Intersection) RETURN count(i) AS total_intersections;
MATCH ()-[r:ROAD]->() RETURN count(r) AS total_roads;
```

**Output:**

| total_intersections |
|--------------------|
| 87,575             |

| total_roads |
|------------|
| 121,961    |

*![Screenshot 1](screenshots/1.png)*

---

## Task 2: Shortest Path Between Two Intersections

**Explanation:** Finds the shortest path between intersection 1 and 2800 using road distances as weights.

**Cypher Query:**

```cypher
MATCH path = shortestPath((start:Intersection {id: 1})-[:ROAD*]-(end:Intersection {id: 2800}))
RETURN [node in nodes(path) | node.id] AS path_ids, 
       reduce(total = 0, r in relationships(path) | total + r.distance) AS total_distance;
```

**Output:**

*![Screenshot 2](screenshots/2.png)*

---

## Task 3: Intersections with Degree > Threshold (e.g., degree > 3)

**Explanation:** Degree = number of roads connected to an intersection. Returns intersections with degree greater than 3.

**Cypher Query:**

```cypher
MATCH (i:Intersection)
WHERE COUNT { (i)-[:ROAD]-() } > 3
RETURN i.id AS intersection_id, COUNT { (i)-[:ROAD]-() } AS degree
ORDER BY degree DESC;
```

**Output :**

*![Screenshot 3](screenshots/3.png)*

---

## Task 4: Centrality Analysis

**Note:** Due to GDS plugin availability constraints, we used degree centrality as a proxy. In road networks, degree strongly correlates with betweenness centrality.

**Cypher Query:**

```cypher
MATCH (i:Intersection)
RETURN i.id AS intersection_id, 
       COUNT { (i)-[:ROAD]-() } AS connectivity_score
ORDER BY connectivity_score DESC
LIMIT 5;
```

**Output :**

*![Screenshot 4](screenshots/4.png)*

---

## Task 5: Simple Dashboard Using Plotly

**Explanation:** Python script connecting to Neo4j to fetch data and generate an interactive dashboard.

**Python Code (`task5_dashboard.py`):**

**To run:**

```bash
pip install neo4j plotly
python task5_dashboard.py
```

**Dashboard Screenshot:**  
*![Screenshot 5](screenshots/5.png)*

---

## Task 6: Degree Distribution Bar Chart

**Explanation:** Shows how many intersections have each degree value (1 through 6).

**Cypher Query:**

```cypher
MATCH (i:Intersection)
RETURN COUNT { (i)-[:ROAD]-() } AS degree, count(*) AS frequency
ORDER BY degree;
```

**Output:**

| degree | frequency |
|--------|-----------|
| 1      | 2,223     |
| 2      | 34,958    |
| 3      | 30,135    |
| 4      | 19,960    |
| 5      | 256       |
| 6      | 43        |

**Key Insight:** Most intersections have degree 2-4, with peak at degree 2 (34,958 intersections).

*![Screenshot 6](screenshots/6.png)*

---

## Task 7: Top 10 Most Connected Intersections

**Explanation:** Identifies intersections with the highest degree (most connections).

**Cypher Query:**

```cypher
MATCH (i:Intersection)
RETURN i.id AS intersection_id, COUNT { (i)-[:ROAD]-() } AS degree
ORDER BY degree DESC
LIMIT 10;
```

**Output:**

*![Screenshot 7](screenshots/7.png)*

---

## Task 8: Intersection Categories by Degree

**Explanation:** Categorizes intersections into Low (1-2), Medium (3-4), and High (5-6) connectivity.

**Cypher Query:**

```cypher
MATCH (i:Intersection)
WITH COUNT { (i)-[:ROAD]-() } AS degree
RETURN 
    CASE
        WHEN degree <= 2 THEN 'Low (1-2)'
        WHEN degree <= 4 THEN 'Medium (3-4)'
        ELSE 'High (5-6)'
    END AS category,
    count(*) AS number,
    round(100.0 * count(*) / (MATCH (i:Intersection) RETURN count(i) AS total), 2) AS percentage
ORDER BY category;
```

**Output:**

*![Screenshot 8](screenshots/8.png)*

---

## Task 9: Degree Distribution Bar Chart (Enhanced)

**Explanation:** Enhanced visualization with both normal and log-scale views to better visualize the sparse hub distribution.

**Cypher Query:**

```cypher
MATCH (i:Intersection)
RETURN COUNT { (i)-[:ROAD]-() } AS degree, count(*) AS frequency
ORDER BY degree;
```

**Python Code (`task9_degree_distribution.py`)**

**To run:**

```bash
python task9_degree_distribution.py
```

**Conclusion:** The network is extremely sparse with very few highly connected hubs.

*![Screenshot 9](screenshots/9.png)*

---

## Summary of Findings

| Task | Description | Key Result |
|------|-------------|------------|
| 1 | Total intersections & roads | 87,575 intersections, 121,961 roads |
| 2 | Shortest path (1 → 2800) | ~425.6 distance units |
| 3 | Degree > 3 | 50,359 intersections |
| 4 | Centrality analysis | Degree 6 = highest (43 intersections) |
| 5 | Plotly dashboard | Interactive HTML dashboard |
| 6 | Degree distribution | Peak at degree 2 (34,958) |
| 7 | Top 10 hubs | All degree 6 intersections |
| 8 | Categories | 57.2% Medium, 42.5% Low, 0.34% High |
| 9 | Enhanced distribution | Sparse network confirmed, avg degree 2.8 |

---

## Repository Structure

```text
neo4j-project/
├── data/
│   └── usa.txt
├── screenshots/
│   ├── 1.png
│   ├── 2.png
│   ├── 3.png
│   ├── 4.png
│   ├── 5.png
│   ├── 6.png
│   ├── 7.png
│   ├── 8.png
│   ├── 9.png
│   └── loading.png
├── .gitignore
├── README.md
├── __init__.py
├── parse_usa.py
├── requirements.txt
├── task5_dashboard.py
└── task9_degree_distribution.py
```

---

**Prepared for:** MSDA9215: Big Data Analytics  
**Date:** April/May 2025

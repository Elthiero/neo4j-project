from neo4j import GraphDatabase
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Connect to Neo4j in Docker
driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "Donambi36"))

with driver.session() as session:
    # Get total counts
    result = session.run("MATCH (i:Intersection) RETURN count(i) AS count")
    intersections = result.single()["count"]
    
    result = session.run("MATCH ()-[r:ROAD]->() RETURN count(r) AS count")
    roads = result.single()["count"]
    
    # Get degree distribution
    degree_dist = session.run("""
        MATCH (i:Intersection) 
        RETURN COUNT { (i)-[:ROAD]-() } AS degree, count(*) AS freq 
        ORDER BY degree
    """).data()
    
    # Get top 10 hubs
    top_hubs = session.run("""
        MATCH (i:Intersection) 
        RETURN i.id AS id, COUNT { (i)-[:ROAD]-() } AS degree 
        ORDER BY degree DESC LIMIT 10
    """).data()

# Create dashboard
fig = make_subplots(rows=2, cols=2, 
                    subplot_titles=("Total Metrics", "Degree Distribution", "Top 10 Hubs", ""))

# Bar chart for totals
fig.add_trace(go.Bar(x=["Intersections", "Roads"], y=[intersections, roads]), row=1, col=1)

# Degree distribution (limit to degree <= 20 for readability)
degrees = [d["degree"] for d in degree_dist if d["degree"] <= 20]
freqs = [d["freq"] for d in degree_dist if d["degree"] <= 20]
fig.add_trace(go.Bar(x=degrees, y=freqs), row=1, col=2)

# Top hubs
hub_ids = [h["id"] for h in top_hubs]
hub_degrees = [h["degree"] for h in top_hubs]
fig.add_trace(go.Bar(x=hub_ids, y=hub_degrees), row=2, col=1)

fig.update_layout(height=800, showlegend=False, title_text="US Road Network Dashboard")
fig.write_html("dashboard.html")
print("Dashboard saved as dashboard.html")
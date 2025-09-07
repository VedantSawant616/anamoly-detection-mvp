import os
from neo4j import GraphDatabase
from dotenv import load_dotenv
import uuid

# Load environment variables from the .env file
load_dotenv()

# Neo4j credentials
uri = os.getenv("NEO4J_URI")
user = os.getenv("NEO4J_USER")
password = os.getenv("NEO4J_PASS")
driver = GraphDatabase.driver(uri, auth=(user, password))

def generate_fraud_graph(transaction_id, output_dir="static"):
    """
    Generates an interactive fraud network graph around a transaction.
    """
    # Ensure static directory exists
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Use a unique file name to avoid caching issues
    unique_id = uuid.uuid4().hex
    output_file = os.path.join(output_dir, f"graph_{transaction_id}_{unique_id}.html")
    
    # Prepare data for vis.js
    nodes = []
    edges = []

    with driver.session() as session:
        # Query to find all related nodes and relationships
        query = """
        MATCH (t:Transaction {id: $transaction_id})<-[:PERFORMED]-(u:User)
        OPTIONAL MATCH (t)-[:USED]->(d:Device)
        OPTIONAL MATCH (d)<-[:USED]-(t2:Transaction)<-[:PERFORMED]-(u2:User)
        WHERE u2 <> u
        RETURN u, d, t, collect(distinct u2) as fraud_users, collect(distinct t2) as fraud_txns
        """
        result = session.run(query, transaction_id=transaction_id).single()

        if not result or not result['u']:
            return None
        
        main_user = result['u']
        main_device = result['d']
        fraud_users = result['fraud_users']
        fraud_txns = result['fraud_txns']
        
        # Add main user and device
        nodes.append({"id": main_user['id'], "label": f"User: {main_user['id']}", "shape": "box", "color": "#1abc9c", "font": {"size": 20}})
        if main_device:
            nodes.append({"id": main_device['id'], "label": f"Device: {main_device['id']}", "shape": "diamond", "color": "#3498db", "font": {"size": 18}})
            edges.append({"from": main_user['id'], "to": main_device['id'], "label": "used", "arrows": "to", "color": "#7f8c8d"})

        # Add transaction node and connect it
        nodes.append({"id": transaction_id, "label": f"TXN: {transaction_id}\n₹{result['t']['amount']}", "shape": "ellipse", "color": "#f1c40f", "font": {"size": 22}})
        edges.append({"from": main_user['id'], "to": transaction_id, "label": "performed", "arrows": "to", "color": "#7f8c8d"})
        if main_device:
            edges.append({"from": transaction_id, "to": main_device['id'], "label": "used", "arrows": "to", "color": "#7f8c8d"})
            
        # Add fraud ring nodes with different styling
        for user, txn in zip(fraud_users, fraud_txns):
            nodes.append({"id": user['id'], "label": f"Fraudster: {user['id']}", "shape": "box", "color": "#e74c3c", "font": {"size": 20}})
            nodes.append({"id": txn['id'], "label": f"Fraud Txn: {txn['id']}\n₹{txn['amount']}", "shape": "ellipse", "color": "#8e44ad", "font": {"size": 20}})
            edges.append({"from": user['id'], "to": txn['id'], "label": "performed", "arrows": "to", "color": "#c0392b"})
            if main_device:
                edges.append({"from": txn['id'], "to": main_device['id'], "label": "used", "arrows": "to", "color": "#c0392b"})
                
    # Generate HTML content with vis.js library
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Fraud Network Graph</title>
        <script type="text/javascript" src="https://cdn.jsdelivr.net/npm/vis-network@9.1.2/standalone/umd/vis-network.min.js"></script>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 0;
                padding: 0;
            }}
            #mynetwork {{
                width: 100%;
                height: 700px;
                border: 1px solid lightgray;
                background-color: #f9f9f9;
            }}
        </style>
    </head>
    <body>
    <div id="mynetwork"></div>
    <script type="text/javascript">
        var nodes = new vis.DataSet({nodes});
        var edges = new vis.DataSet({edges});

        var data = {{
            nodes: nodes,
            edges: edges
        }};

        // Improved vis.js options for better layout and aesthetics
        var options = {{
            nodes: {{
                shape: 'dot',
                size: 25,
                font: {{
                    size: 15,
                    color: '#000',
                    face: 'Arial'
                }},
                borderWidth: 2,
                shadow:true
            }},
            edges: {{
                color: 'gray',
                smooth: {{
                    enabled: true,
                    type: 'dynamic'
                }},
                arrows: {{
                    to: {{enabled: true, scaleFactor: 1.2}}
                }}
            }},
            physics: {{
                // Use the barnesHut algorithm for better node repulsion and a clean layout
                barnesHut: {{
                    gravitationalConstant: -5000,
                    centralGravity: 0.3,
                    springLength: 200,
                    springConstant: 0.04,
                    damping: 0.2,
                    avoidOverlap: 0.8
                }},
                solver: 'barnesHut',
                // This is the key to stopping the constant movement
                stabilization: {{
                    enabled: true,
                    iterations: 1000
                }}
            }},
            interaction: {{
                navigationButtons: true,
                keyboard: true,
                zoomView: true,
                dragView: true,
                tooltipDelay: 300,
                hideEdgesOnDrag: true,
            }}
        }};

        var container = document.getElementById('mynetwork');
        var network = new vis.Network(container, data, options);
        
        // Disable physics once stabilization is complete
        network.on("stabilizationIterationsDone", function () {{
          network.setOptions( {{ physics: false }} );
        }});
        
    </script>
    </body>
    </html>
    """
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    return os.path.basename(output_file)

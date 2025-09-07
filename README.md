## Anamoly Detection MVP
Minimal Viable Product (MVP) for a smart fraud detection system. It uses a special kind of database called a graph database to map out connections between users, devices, and transactions. By visualizing these connections, the system can automatically spot suspicious groups of activities, often called "fraud rings," which are very hard to find with traditional methods.

### Key Features
-Smart Risk Engine: The system doesn't rely on just one rule. It combines multiple factors to calculate a risk score.

-Shared Devices: Flags transactions where a single device is used by multiple different people.

-Transaction Speed: Catches users making too many transactions in a very short period.

-Unusually High Amounts: Identifies purchases that are much larger than a user's typical spending habits.

-Location Mismatch: Detects a user making transactions from two far-apart locations in a short amount of time.

### How to Run the Project (Step-by-Step Guide)

#### 1) Install the following on your system:-
 -Python: download it from python.org
 
 -Neo4j Desktop:  download it from neo4j.com

#### 2) Set Up the Database
 1) Open Neo4j Desktop.
 2) Click "Add Database" and give it a name and set a password.
 3) Make sure the database is running (the status should be "Running").

#### 3) Set Up the Project on Your Computer
 1) Open your command line or terminal.
 2) Navigate to where you want to save the project using the *cd* command.
 3) Download the project files from GitHub to your computer.
```bash
git clone [https://github.com/VedantSawant616/anamoly-detection-mvp.git](https://github.com/VedantSawant616/anamoly-detection-mvp.git)
cd anamoly-detection-mvp
```
 4) Install the project's required tools. This creates an isolated environment so nothing conflicts with your computer.
```bash
python -m venv venv
venv\Scripts\activate
```
 5) Now, install all the project's libraries.
```bash
pip install flask neo4j python-dotenv networkx matplotlib faker
```
#### 4) Connect to Your Database
 1) Inside the project folder, create a new file and name it .env
 2) Open this file in any text editor and paste in the following lines. Replace your_neo4j_password with the password you set up earlier in Neo4j.
```bash
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASS=your_neo4j_password
```
#### 5) Run the Application
 1) In your terminal, make sure you are in the project folder and the virtual environment is active.

 2) Run the main application. This will automatically set up the database and start the web server.
```bash
python main.py
```
 3) You will see a message in the terminal that the server has started. Now, open your web browser and go to 
```bash
http://127.0.0.1:5000
```
#### 6) Test the Fraud Detection
 On the dashboard, you can enter a transaction ID to see the analysis. Try these IDs to see the different fraud rules in action

### Project Files
```bash

├── .env                  # Your database password file (ignored by Git)
├── main.py               # The main brain of the app
├── generate_data.py      # Creates the fake data for testing
├── fraud_graph.py        # Generates the awesome network graph
├── requirements.txt      # Lists all the libraries needed
└── templates/
    ├── index.html        # The main dashboard page you see
    └── graph_view.html   # The page that shows the network graph
```

### Future Scopes
 - ##### MVP serves as a strong foundation for a more advanced anomaly detection system. Here are some ideas for future development to take the project to the next level:

  -Real-time Data Ingestion: Integrate a streaming platform like Kafka or RabbitMQ to process transactions as they happen, moving beyond a simulated data set.
 
  -Machine Learning Integration: Use Graph Neural Networks (GNNs) or other machine learning models to identify more complex, non-rule-based anomalies.

  -Enhanced Dashboard: Improve the user interface with a full-fledged dashboard that includes historical data, user profiles, and filtering options.

  -Advanced Fraud Rules: Develop more sophisticated detection rules, such as analyzing transaction time-of-day, payee relationships, and account age.

  -User Authentication: Implement a simple login system to manage different user roles (e.g., analyst, administrator) and permissions.

  -Alerting System: Add a feature to send automated alerts (e.g., email, SMS) when a high-risk transaction is detected.

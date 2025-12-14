from flask import Flask, jsonify, render_template_string
import random
import datetime

app = Flask(__name__)

# --- Simulated Blockchain Data ---
blocks = []
balances = {"270e201ef5422ee9c04432886655f414c76d4cd48723923316746be7165d17a8": 10050.0}
wallet_id = list(balances.keys())[0]

def add_block(amount_mined, task_reward=0):
    index = len(blocks)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    prev_hash = blocks[-1]['hash'] if blocks else '0'*64
    nonce = random.randint(1000, 100000)
    hash_val = f"{random.randint(0,99999999999999999999):064x}"
    
    tx = []
    if amount_mined > 0:
        balances[wallet_id] += amount_mined
        tx.append({"sender": "NETWORK", "recipient": wallet_id, "amount": amount_mined, "signature": "reward"})
    if task_reward > 0:
        balances[wallet_id] += task_reward
        tx.append({"sender": "TASK", "recipient": wallet_id, "amount": task_reward, "signature": "task_reward"})

    block = {"index": index, "time": timestamp, "transactions": tx, "hash": hash_val, "prev": prev_hash, "nonce": nonce}
    blocks.append(block)

# Simulate some blocks
for i in range(10):
    mined = random.randint(5, 50)
    task = random.randint(0, 20)
    add_block(mined, task)

# --- Routes ---
@app.route('/')
def home():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
    <title>ENKARE NETWORK - ENKX Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {background: #0c0c0d; color: white; font-family: Arial;}
        h1 {color: #f26822;}
        .card {background: #1a1a1a; padding: 20px; margin: 10px; border-radius: 10px; display: inline-block;}
        .charts {display:flex; flex-wrap: wrap;}
        canvas {background: #1a1a1a; border-radius:10px; margin: 10px;}
    </style>
    </head>
    <body>
        <h1>ENKARE NETWORK - ENKX Dashboard</h1>
        <div class="card">
            <h2>Wallet ID:</h2>
            <p>{{ wallet_id }}</p>
            <h2>Balance:</h2>
            <p>{{ balance }} ENKX</p>
        </div>
        <div class="charts">
            <canvas id="balanceChart" width="400" height="200"></canvas>
            <canvas id="blocksChart" width="400" height="200"></canvas>
        </div>
        <script>
            const balanceData = {{ balance_history }};
            const blockData = {{ block_history }};

            const ctx1 = document.getElementById('balanceChart').getContext('2d');
            const balanceChart = new Chart(ctx1, {
                type: 'line',
                data: {
                    labels: balanceData.map((_,i)=>i+1),
                    datasets: [{
                        label: 'Balance Over Blocks',
                        data: balanceData,
                        borderColor: '#f26822',
                        fill: true,
                        backgroundColor: 'rgba(242,104,34,0.2)'
                    }]
                }
            });

            const ctx2 = document.getElementById('blocksChart').getContext('2d');
            const blocksChart = new Chart(ctx2, {
                type: 'bar',
                data: {
                    labels: blockData.map((b)=>b.index+1),
                    datasets: [{
                        label: 'Mined Amount + Task Reward',
                        data: blockData.map(b=>b.transactions.reduce((sum,tx)=>sum+tx.amount,0)),
                        backgroundColor: '#22f2a1'
                    }]
                }
            });
        </script>
    </body>
    </html>
    """
    balance_history = [balances[wallet_id]]
    cumulative = 10050
    for b in blocks:
        cumulative += sum(tx['amount'] for tx in b['transactions'])
        balance_history.append(cumulative)

    return render_template_string(html,
                                  wallet_id=wallet_id,
                                  balance=balances[wallet_id],
                                  balance_history=balance_history,
                                  block_history=blocks)

@app.route('/chain')
def chain():
    return jsonify(blocks)

@app.route('/balances')
def get_balances():
    return jsonify(balances)

if __name__ == '__main__':
    app.run(debug=True)

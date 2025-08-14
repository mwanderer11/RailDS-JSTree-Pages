from flask import Flask, jsonify, request, session, render_template
from functions import discover_moxa, connect_to_device
import io
import threading
import numpy as np

tree_data = []

manufacturers = {'switch machine': {'a': "data A", 'b': "data B", 'c': "data C"}}
# Sample  tree data structure that can be used with my code on the moxa
"""    {"id": "1","parent": "#", "text": "Green Line", "type": "line"},
    {"id": "2", "parent": "1", "text": "Wayside", "type": "location"},
    {"id": "7", "parent": "2", "text": "Moxa", "type": "asset", "a_attr": {"href":"/sensors"}},
    {"id": "3", "parent": "7", "text": "Current sensor", "type": "asset", "a_attr": {"href":"/sensors/current_page"}},
    {"id": "4", "parent": "7", "text": "Ultrasonic distance sensor", "type": "asset", "a_attr": {"href":"/sensors/distance_page"}},
    {"id": "5", "parent": "7", "text": "Proximity sensor", "type": "asset", "a_attr": {"href":"/sensors/proxsensor"}},
    {"id": "6", "parent": "7", "text": "Track Switch", "type": "asset", "a_attr": {"href":"/sensors/track_switch_page"}}] """


app = Flask(__name__)
   
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
    response.headers.add('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
    return response

@app.route('/')
def home():
    return render_template('index.html')

# Route to fetch tree data
@app.route('/tree_data')
def tree_data_api():
    return jsonify(tree_data)

# Route to add a node to tree data
@app.route('/add_node', methods=['POST'])
def add_node():
    global tree_data
    data = request.get_json()

    new_node = data.get("node")
    new_id = new_node.get("id") or str(len(tree_data) + 1)

    tree_data.append({
        "id": new_id,
        "text": new_node["text"],
        "type" : new_node["type"],
        "parent": new_node["parent"],
        "a_attr": {"href": "#"}
    })

    return jsonify(success=True)

@app.route('/delete_node', methods=['POST'])
def delete_node():
    data = request.get_json()
    node_id = data.get("id")

    global tree_data
    tree_data = [node for node in tree_data if (node["id"] != node_id)]
    tree_data = [node for node in tree_data if node not in delete_children(node_id, [])]

    return jsonify(success=True)

def delete_children(node_id, tree_temp):
    global tree_data

    for node in tree_data:
        if node["parent"] == node_id:
            delete_children(node["id"], tree_temp)  
            tree_temp.append(node)

    return tree_temp

@app.route('/details/<node_id>')
def details(node_id):
    node = '#'
    parent = '#'
    for n in tree_data:
        if n["id"] == node_id:
            node = n
            parent = n['parent']
            break
    for n in tree_data:
        if n["id"] == parent:
            parent = n
            break
    return render_template('details.html', node=node, parent=parent, tree_data=tree_data)

@app.route('/save_ip', methods=['POST'])
def save_ip():
    data = request.get_json()
    node_id = data.get("node_id")
    ip_address = data.get("ip_address")

    global tree_data

    for node in tree_data:
        if node["id"] == node_id:
            node["ip_address"] = ip_address
            break

    return jsonify(success=True)

@app.route('/save_fqdn', methods=['POST'])
def save_fqdn():
    data = request.get_json()
    node_id = data.get("node_id")
    fqdn = data.get("fqdn")

    global tree_data

    for node in tree_data:
        if node["id"] == node_id:
            node["fqdn"] = fqdn
            break

    return jsonify(success=True)

@app.route('/save_location', methods=['POST'])
def save_location():
    data = request.get_json()
    node_id = data.get("node_id")
    location = data.get("location")
    parent_line = data.get("line")

    global tree_data

    for node in tree_data:
        if node['text'] == parent_line:
            line_id = node['id']
            break

    for node in tree_data:
        if node['text'] == location and node['parent'] == line_id:
            parent_id = node['id']
            break

    for node in tree_data:
        if node["id"] == node_id:
            node["parent"] = parent_id
            break

    return jsonify(success=True)

@app.route('/find_devices')
def find_devices():
    return render_template('moxa.html', devices=[])

@app.route('/discover_moxa', methods=['POST'])
def discover_moxa_api():
    devices = discover_moxa()
    return jsonify(devices)

@app.route('/connect_to_moxa', methods=['POST'])
def connect_to_moxa_api():
    data = request.get_json()
    ip = data.get("ip")
    success = connect_to_device(ip)
    print(f"Connection success: {success}")
    return jsonify(success=success)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
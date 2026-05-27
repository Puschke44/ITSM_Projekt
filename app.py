from flask import Flask, render_template, request, jsonify, redirect
import requests
from dotenv import load_dotenv
load_dotenv()
import os
import socket

app = Flask(__name__)

# Get auth from .env
API_User_ITSM = os.getenv("API_User_ITSM")
PASSWORD = os.getenv("PASSWORD")
url = os.getenv("url")


# Set proper headers
headers = {"Content-Type":"application/json", "Accept":"application/json"}
headerElements = ["number", "opened_at", "description", "short_description", "state"]

def get_state_string(state_number):
    state_mapping = {
        "1": "New",
        "2": "In Progress",
        "3": "On Hold",
        "6": "Resolved",
        "7": "Closed",
        "8": "Canceled"
    }
    return state_mapping.get(state_number, "Unknown")

def get_sys_id_from_number(number):
    query = f"number={number}"
    response = requests.get(f"{url}?sysparm_query={query}", auth=(API_User_ITSM, PASSWORD), headers=headers)
    
    if response.status_code != 200 or not response.json().get('result'):
        print('Status:', response.status_code, 'Headers:', response.headers, 'Error Response:', response.json())
        return None

    incident = response.json().get('result', [])[0]
    return incident.get('sys_id')


@app.route('/')
def index():
    url = request.base_url + "getAllIncidents"
    return redirect(url, code=302)

@app.route('/info')
def info():
    version = "1.0.1" #Ändern nach jedem Update der Anwendung
    hostname = socket.gethostname()
    return jsonify(version=version, hostname=hostname)

@app.route('/getAllIncidents')
def getAllIncidents():
    if not API_User_ITSM or not PASSWORD:
        return "Login credentials are not set. Please configure the environment variables.", 500

    sortBy = request.args.get('sortBy')
    if(sortBy is None):
        sortBy = "number"

    response = requests.get(url, auth=(API_User_ITSM, PASSWORD), headers=headers)
    if response.status_code != 200: 
        print('Status:', response.status_code, 'Headers:', response.headers, 'Error Response:',response.json())
        return "Error retrieving incidents", 500

    ret = []
    for incident in response.json().get('result', []):
        element = [incident[headerElement] for headerElement in headerElements]
        ret.append(element)
    ret.sort(key=lambda x: x[headerElements.index(sortBy)])

    for incident in ret:
        state_index = headerElements.index("state")
        incident[state_index] = get_state_string(incident[state_index])

    return render_template('displayIncidents.html', records=ret, header=headerElements)

@app.route('/displayCreateIncidentForm')
def displayCreateIncidentForm():
    return render_template('createIncidentForm.html')

@app.route('/createIncident', methods=['POST'])
def createIncident():
    if not API_User_ITSM or not PASSWORD:
        return "Login credentials are not set. Please configure the environment variables.", 500

    if request.method == 'POST':
        result = request.form
        requestData = {"description": result['description'], "short_description": result['short_description']}
        response = requests.post(url, auth=(API_User_ITSM, PASSWORD), headers=headers, json=requestData)

        if response.status_code < 200 or response.status_code >= 300:
            print('Status:', response.status_code, 'Headers:', response.headers, 'Error Response:', response.json())
            return "Error creating incident", 500

        incident = response.json().get('result', {})
        ret = [[incident.get(headerElement) for headerElement in headerElements]]

        for incident in ret:
            state_index = headerElements.index("state")
            incident[state_index] = get_state_string(incident[state_index])

        return render_template('displayIncidents.html', records=ret, header=headerElements)

@app.route('/displayEditIncidentForm')
def displayEditIncidentForm():
    number = request.args.get('number', "")
    description = request.args.get('description', "")
    short_description = request.args.get('short_description', "")
    return render_template('editIncident.html', number=number, description=description, short_description=short_description)

@app.route('/editIncident', methods=['POST'])
def editIncident():
    if not API_User_ITSM or not PASSWORD:
        return "Login credentials are not set. Please configure the environment variables.", 500

    if request.method == 'POST':
        result = request.form
        number = result['number']
        sys_id = get_sys_id_from_number(number)
        
        if not sys_id:
            return render_template('incident_not_found.html'), 404
        
        url1 = f"{url}/{sys_id}"
        requestData = {"description": result['description'], "short_description": result['short_description']}
        response = requests.put(url1, auth=(API_User_ITSM, PASSWORD), headers=headers, json=requestData)

        if response.status_code < 200 or response.status_code >= 300:
            print('Status:', response.status_code, 'Headers:', response.headers, 'Error Response:', response.json())
            return "Error updating incident", 500

        incident = response.json().get('result', {})
        ret = [[incident.get(headerElement) for headerElement in headerElements]]

        for incident in ret:
            state_index = headerElements.index("state")
            incident[state_index] = get_state_string(incident[state_index])

        return render_template('displayIncidents.html', records=ret, header=headerElements)


@app.route('/displayGetIncidentsByDateForm')
def displayGetIncidentsByDateForm():
    return render_template('getIncidentsByDate.html')

@app.route('/getIncidentsByDate', methods=['GET'])
def getIncidentsByDate():
    if not API_User_ITSM or not PASSWORD:
        return "Login credentials are not set. Please configure the environment variables.", 500

    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    query = f"opened_atBETWEEN{start_date}@{end_date}"
    response = requests.get(f"{url}?sysparm_query={query}", auth=(API_User_ITSM, PASSWORD), headers=headers)

    if response.status_code != 200:
        print('Status:', response.status_code, 'Headers:', response.headers, 'Error Response:', response.json())
        return "Error retrieving incidents by date", 500

    ret = [[incident[headerElement] for headerElement in headerElements] for incident in response.json().get('result', [])]

    for incident in ret:
            state_index = headerElements.index("state")
            incident[state_index] = get_state_string(incident[state_index])

    return render_template('displayIncidents.html', records=ret, header=headerElements)

@app.route('/displayGetIncidentsByStateForm')
def displayGetIncidentsByStateForm():
    return render_template('getIncidentsByState.html')

@app.route('/getIncidentsByState', methods=['GET'])
def getIncidentsByState():
    if not API_User_ITSM or not PASSWORD:
        return "Login credentials are not set. Please configure the environment variables.", 500

    state = request.args.get('state')
    query = f"state={state}"
    response = requests.get(f"{url}?sysparm_query={query}", auth=(API_User_ITSM, PASSWORD), headers=headers)

    if response.status_code != 200:
        print('Status:', response.status_code, 'Headers:', response.headers, 'Error Response:', response.json())
        return "Error retrieving incidents by state", 500

    ret = [[incident[headerElement] for headerElement in headerElements] for incident in response.json().get('result', [])]

    for incident in ret:
            state_index = headerElements.index("state")
            incident[state_index] = get_state_string(incident[state_index])

    return render_template('displayIncidents.html', records=ret, header=headerElements)

@app.route('/displayGetIncidentByNumberForm')
def displayGetIncidentBySysIDForm():
    return render_template('getIncidentByNumber.html')


@app.route('/getIncidentByNumber', methods=['GET'])
def getIncidentByNumber():
    if not API_User_ITSM or not PASSWORD:
        return "Login credentials sind nicht gesetzt. Bitte konfigurieren Sie die Umgebungsvariablen.", 500

    number = request.args.get('number')
    if not number:
        return "Task Effective Number ist erforderlich, um den Vorfall zu finden.", 400

    sys_id = get_sys_id_from_number(number)
    
    if not sys_id:
        return render_template('incident_not_found.html'), 404

    response = requests.get(f"{url}/{sys_id}", auth=(API_User_ITSM, PASSWORD), headers=headers)

    if response.status_code != 200:
        print('Status:', response.status_code, 'Headers:', response.headers, 'Error Response:', response.json())
        return "Fehler beim Abrufen des Vorfalls nach task_effective_number", 500

    incident = response.json().get('result', {})
    if not incident:
        return "Kein Vorfall mit der angegebenen task_effective_number gefunden.", 404

    ret = [[incident.get(headerElement) for headerElement in headerElements]]

    for incident in ret:
        state_index = headerElements.index("state")
        incident[state_index] = get_state_string(incident[state_index])

    return render_template('displayIncidents.html', records=ret, header=headerElements)


@app.route('/displayDeleteIncidentForm')
def displayDeleteIncidentForm():
    return render_template('deleteIncident.html')

@app.route('/deleteIncident', methods=['POST'])
def deleteIncident():
    if not API_User_ITSM or not PASSWORD:
        return "Login credentials are not set. Please configure the environment variables.", 500

    number = request.form.get('number')
    sys_id = get_sys_id_from_number(number)
    
    if not sys_id:
        return render_template('incident_not_found.html'), 404
    
    url1 = f"{url}/{sys_id}"
    response = requests.delete(url1, auth=(API_User_ITSM, PASSWORD), headers=headers)

    if response.status_code < 200 or response.status_code >= 300:
        print('Status:', response.status_code, 'Headers:', response.headers, 'Error Response:', response.json())
        return "Error deleting incident", 500

    return redirect('/getAllIncidents', code=302)



if __name__ == "__main__":
    app.run()
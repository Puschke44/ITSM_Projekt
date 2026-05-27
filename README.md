# ITSM-Beleg
Willkommen im Repository des ITSM Beleg im SoSe2024 der Gruppe 4.

## Service-Now Instanz Nutzer
Ein neuer Nutzer in der Service-Now Instanz wurde erstellt und ihm wurden folgende Rollen und Gruppen zugewiesen: 

![Screenshot vom erstellten Nutzer in Service-Now](images/Service-Now_Nutzer.png)

Roles: itil, itil_admin, incident_manager.

Groups: Service Desk, Incident Management.

## Lokal ausführen
Um die Software Lokal in Docker auszuführen führen Sie bitte folgende Schritte durch:

**Schritt 1:** Erstellen einer `.env` Datei
    
- Erstellen Sie in einem lokalen Verzeichnis auf Ihrem Rechner eine `.env` Datei und speichern darin folgende Inhalte in folgender Form:

```.env
API_User_ITSM="IHRE USER_ID"
PASSWORD="PASSWORD DES USERS"
url="IHRE SERVICE NOW INSTANZ URL"api/now/table/incident
```

- Der Inhalt der `.env` Datei sollte dann wie im folgenden Beispiel aussehen:

```.env
API_User_ITSM=max.mustermann
PASSWORD=TestPasswort123
url=https://nowlearning-nlinst12345678-1234.lab.service-now.com/api/now/table/incident
```

- Nach Erstellung dieser `.env` Datei wechseln Sie in der Konsole in das Verzeichnis in dem die Datei liegt und führen die folgenden Schritte aus.

**Schritt 2:** `docker login registry.gitlab.com` 

**Schritt 3:** `docker pull registry.gitlab.com/itsmsose2024/gruppe4/itsm-beleg:latest`

**Schritt 4:** `docker run -d -p 5001:5000 --name ITSMBelegApp --env-file .env registry.gitlab.com/itsmsose2024/gruppe4/itsm-beleg:latest` 

**Schritt 5:** Nun erreichen Sie über `http://localhost:5001` im Browser die WebApp. 

## Cloud Hosting
Screenshot von ausgerollter WebApp.

![Screenshot von ausgerollter WebApp](images/Cloud_Hosting_Screenshot.png)

## Kubernetes
Kubernetes Deployments und Services.

![Kubernetes Deployments und Servcies](images/Kubectl_Deployments_Services.png)

LoadBalancer für Kubernetes Deployment.

![Kubernetes Deployment Pod 1](images/kubernetes_deployment_1.png)

![Kubernetes Deployment Pod 2](images/kubernetes_deployment_2.png)

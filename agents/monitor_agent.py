"""
SENTINEL SOC AI COMPLETE PIPELINE

Agents:

1 Monitor
2 Diagnosis
3 Threat Intelligence
4 Risk Scoring
5 Incident Response
6 Alert Manager
7 Report Generator
8 Learning Agent
"""


import json
import sys
import os


sys.path.insert(
0,
os.path.join(
os.path.dirname(__file__),
".."
)
)



from agents.diagnostician_agent import diagnose_multiple

from agents.incident_response_agent import create_response

from agents.alert_manager_agent import create_alerts

from agents.threat_intelligence_agent import analyze_threats

from agents.risk_scoring_agent import calculate_risk

from agents.report_generator_agent import generate_report

from agents.learning_agent import learn


from tools.mcp_tools import (
GetServerStatusTool,
GetLogsTool
)



def monitor():



    servers=json.loads(
    GetServerStatusTool().run()
    )["results"]



    errors=json.loads(
    GetLogsTool().run(
    log_level="ERROR",
    limit=100
    )
    )



    anomalies=[]



    for s in servers:


        reasons=[]


        if s["cpu_usage_percent"]>85:

            reasons.append(
            "High CPU"
            )


        if s["memory_usage_percent"]>85:

            reasons.append(
            "High Memory"
            )



        logs=[

        x for x in errors

        if x["server_id"]==s["server_id"]

        ]



        if logs:

            reasons.append(
            f"{len(logs)} ERROR logs"
            )



        if reasons:


            anomalies.append({

            "server_id":s["server_id"],

            "hostname":s["hostname"],

            "severity":"CRITICAL",

            "reasons":reasons

            })



    return anomalies





if __name__=="__main__":



    print("\n=== SENTINEL SOC START ===")



    anomalies=monitor()


    diagnosis=diagnose_multiple(
    anomalies
    )



    threats=analyze_threats(
    anomalies
    )



    risk=calculate_risk(
    threats
    )



    response=create_response(
    diagnosis
    )



    alerts=create_alerts(
    response
    )



    report=generate_report(
    alerts,
    risk
    )



    memory=learn(
    report
    )



    print(
    json.dumps(
    report,
    indent=4
    )
    )



    print(
    "\nLearning:",
    memory
    )


    print(
    "\n=== SENTINEL SOC COMPLETE ==="
    )